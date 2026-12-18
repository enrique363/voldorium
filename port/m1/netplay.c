/* Online versus with GGPO (third_party/ggpo, docs/phase4-ggpo-state.md).
 *
 * M1_NET=local_port,player,remote_ip:remote_port[,delay]
 *   player 1 or 2 (port A or B), delay = local input delay in fights, in frames (default 2).
 *   M1_NET_MENU_DELAY: input delay outside fights (default 8; lockstep there runs at full
 *   speed only while this covers the one-way latency).
 * Example on one machine: M1_NET=7000,1,127.0.0.1:7001 and M1_NET=7001,2,127.0.0.1:7000.
 *
 * The game owns the frame loop, while GGPO wants to load a state and re-simulate frames from
 * inside its callbacks. So GGPO runs on a driver fiber of its own: the hook at the top of
 * main's loop (state.c, the save point) switches to the driver, and the driver runs a frame by
 * switching back to the game until the next hook. The driver is a fiber on Windows and a ucontext
 * on Linux; both sides of a match run the same frames and exchange the same packets. Loading a state while the game waits at the
 * hook and then running frames is the rewind the SyncTest checks.
 *
 * Inputs: the button word of each player (Dreamcast bits, 1 = pressed). The Maple layer serves
 * controllers in ports A and B from the synchronised inputs (maple.c). Local input is the
 * window's keyboard / pad, plus M1_PADS, which counts netplay frames in this mode.
 *
 * Rollback only in fights: outside game mode 1 the SDK threads load data from disc, and a
 * rewind does not rewind their host stacks. There the prediction window is 1 frame
 * (ggpo_set_prediction_window, a small addition to the vendored GGPO), so every frame runs on
 * confirmed inputs (lockstep, hidden by the input delay); in fights it is 8.
 *
 * A match from the in-game lobby (online.c, config.c --versus, M1_NET_PRELUDE=1) first boots both
 * sides offline on the same scripted inputs into VS BATTLE character select, unpaced and not
 * drawn; boot is deterministic, so both arrive there in the same state, and GGPO starts there.
 *
 * Re-simulated frames are not drawn and not paced. Every 60 frames each side prints the state
 * checksum of a frame 10 frames back (past the prediction window, so final); comparing the
 * two logs shows whether the peers stayed in sync.
 */
#include "m1.h"
#include <stdlib.h>
#include <string.h>

int m1_net_active;	/* a netplay session runs: Maple serves both ports from net_pads */
int m1_resim;		/* the frame being run is a GGPO re-simulation: do not draw or pace */
u16 net_pads[2];
int net_local_port = -1;	/* the local player's port (0 = A) in netplay: maple.c's rumble goes to this player only */

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#else
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <time.h>
#include <ucontext.h>
typedef int SOCKET;
#define INVALID_SOCKET (-1)
#define closesocket close
#define Sleep(ms) usleep((ms) * 1000)
#define CALLBACK
#endif
#include <stdbool.h>
#include "ggponet.h"

u32 state_size(void);
void state_save(const SH4 *c, u8 *buf);
void state_load(SH4 *c, const u8 *buf);
u64 state_checksum(const u8 *buf);
void *m1_fiber_current(void);
u32 maple_script_buttons(u64 frame);
u32 video_buttons(void);
void video_title(const char *status);

static GGPOSession *gs;
static GGPOPlayerHandle local_h, remote_h;
static char peer_name[96];

void online_return(const char *why);

#ifdef _WIN32
static void *game_fiber, *driver_fiber;
static void to_game(void) { SwitchToFiber(game_fiber); }
static void to_driver(void) { game_fiber = m1_fiber_current(); SwitchToFiber(driver_fiber); }
#else
static ucontext_t game_uc, driver_uc;
static void *driver_fiber;	/* the driver's stack once started */
static void to_game(void) { swapcontext(&driver_uc, &game_uc); }
static void to_driver(void) { swapcontext(&game_uc, &driver_uc); }
#endif

/* milliseconds and seconds on a monotonic clock */
static u32 now_ms(void)
{
#ifdef _WIN32
	return GetTickCount();
#else
	struct timespec t;
	clock_gettime(CLOCK_MONOTONIC, &t);
	return (u32)((u64)t.tv_sec * 1000 + (u64)t.tv_nsec / 1000000);
#endif
}
static double now_s(void)
{
#ifdef _WIN32
	static LARGE_INTEGER freq;
	LARGE_INTEGER c;
	if (!freq.QuadPart)
		QueryPerformanceFrequency(&freq);
	QueryPerformanceCounter(&c);
	return (double)c.QuadPart / (double)freq.QuadPart;
#else
	struct timespec t;
	clock_gettime(CLOCK_MONOTONIC, &t);
	return (double)t.tv_sec + (double)t.tv_nsec * 1e-9;
#endif
}
static int prelude = -1;
static int running, sleep_frames, delay = 2, menu_delay = 8, in_fight = -1;
static u64 netframe, resims, rollbacks;

/* window title: connection state, then ping, frames ahead and rollbacks once a second */
static void show_status(void)
{
	static u32 last;
	const u32 now = now_ms();
	if (now - last < 1000)
		return;
	last = now;
	char t[160];
	if (!running)
		snprintf(t, sizeof(t), "waiting for %s", peer_name);
	else
	{
		GGPONetworkStats st = { 0 };
		ggpo_get_network_stats(gs, remote_h, &st);
		snprintf(t, sizeof(t), "online, ping %d ms, %llu rollbacks", st.network.ping, (unsigned long long)rollbacks);
	}
	video_title(t);
}

/* state buffers: GGPO keeps up to 10 saved frames, so a fixed pool avoids 8 MB mallocs */
#define POOL 16
static u8 *pool[POOL];
static int pool_used[POOL];
static u8 *pool_get(void)
{
	for (int i = 0; i < POOL; i++)
		if (!pool_used[i])
		{
			if (!pool[i] && !(pool[i] = malloc(state_size())))
				break;
			pool_used[i] = 1;
			return pool[i];
		}
	m1_stop("net: state buffer pool exhausted");
	return 0;
}
static void pool_put(void *b)
{
	for (int i = 0; i < POOL; i++)
		if (pool[i] == b)
			pool_used[i] = 0;
}

/* the checksum of every 60th frame (frame % 60 == 50), kept until it is final */
static u64 sums[16];
static int sum_frame[16];

static void run_frame(void) { to_game(); }	/* back at the next loop top */

static bool __cdecl cb_begin(const char *game) { (void)game; return true; }
static bool __cdecl cb_save(unsigned char **buffer, int *len, int *checksum, int frame)
{
	u8 *b = pool_get();
	state_save(m1_cpu, b);
	*buffer = b;
	*len = (int)state_size();
	*checksum = 0;
	if (frame % 60 == 50)
	{
		sums[(frame / 60) & 15] = state_checksum(b);
		sum_frame[(frame / 60) & 15] = frame;
	}
	return true;
}
static bool __cdecl cb_load(unsigned char *buffer, int len)
{
	(void)len;
	state_load(m1_cpu, buffer);
	rollbacks++;
	return true;
}
static bool __cdecl cb_log(char *filename, unsigned char *buffer, int len)
{
	(void)filename; (void)buffer; (void)len;
	return true;
}
static void __cdecl cb_free(void *buffer) { pool_put(buffer); }
static bool __cdecl cb_advance(int flags)
{
	(void)flags;
	int disconnected;
	ggpo_synchronize_input(gs, net_pads, sizeof(net_pads), &disconnected);
	m1_resim = 1;
	run_frame();
	m1_resim = 0;
	resims++;
	ggpo_advance_frame(gs);
	return true;
}
static bool __cdecl cb_event(GGPOEvent *e)
{
	switch (e->code)
	{
	case GGPO_EVENTCODE_CONNECTED_TO_PEER: printf("net: connected to peer\n"); break;
	case GGPO_EVENTCODE_SYNCHRONIZING_WITH_PEER: break;
	case GGPO_EVENTCODE_SYNCHRONIZED_WITH_PEER: printf("net: synchronized with peer\n"); break;
	case GGPO_EVENTCODE_RUNNING: printf("net: running\n"); running = 1; break;
	case GGPO_EVENTCODE_TIMESYNC: sleep_frames = e->u.timesync.frames_ahead; break;
	case GGPO_EVENTCODE_CONNECTION_INTERRUPTED: printf("net: connection interrupted\n"); break;
	case GGPO_EVENTCODE_CONNECTION_RESUMED: printf("net: connection resumed\n"); break;
	case GGPO_EVENTCODE_DISCONNECTED_FROM_PEER:
		if (prelude)
			online_return("The connection to your opponent was lost.");
		m1_stop("net: peer disconnected");
		break;
	default: break;
	}
	fflush(stdout);
	return true;
}

/* 60 Hz on the wall clock, giving GGPO the network while waiting */
static void wait_next_frame(void)
{
	static double next;
	if (!next)
		next = now_s();
	next += 1.0 / video_pace_hz();	/* 60, or 62 when VSync paces (render.c) */
	for (;;)
	{
		const double now = now_s(), left = next - now;
		if (left < -0.1)
			next = now;	/* far behind: restart the schedule */
		if (left <= 0)
			break;
		ggpo_idle(gs, left > 0.002 ? (int)(left * 1000) - 1 : 0);
	}
}

#ifdef _WIN32
static void CALLBACK driver(void *arg)
{
	(void)arg;
#else
static void driver(void)
{
#endif
	for (;;)
	{
		m1_check_watchdog();	/* the game's V Blank check does not run while this waits */
		show_status();
		if (!running)
		{
			static u32 since;
			if (!since)
				since = now_ms();
			if (prelude && now_ms() - since > 20000)	/* a lobby match that never connects */
			{
				online_return("Could not connect. Check your firewall.");
			}
			ggpo_idle(gs, 5);
			continue;
		}
		if (sleep_frames > 0)	/* GGPO timesync: this side is ahead, skip a frame */
		{
			sleep_frames--;
			wait_next_frame();
			continue;
		}
		const int fight = rd32(0x8c24a584) == 1;
		if (fight != in_fight)
		{
			/* fights: rollback with a short input delay; elsewhere lockstep, with a delay
			   long enough to cover the network (GGPO repeats or drops local inputs to
			   follow a delay change) */
			in_fight = fight;
			ggpo_set_prediction_window(gs, fight ? 8 : 1);
			ggpo_set_frame_delay(gs, local_h, fight ? delay : menu_delay);
		}
		u16 local = (u16)(maple_script_buttons(netframe) | video_buttons());
		if (!GGPO_SUCCEEDED(ggpo_add_local_input(gs, local_h, &local, sizeof(local))))
		{
			ggpo_idle(gs, 1);	/* prediction barrier: wait for the remote inputs */
			continue;
		}
		int disconnected;
		if (GGPO_SUCCEEDED(ggpo_synchronize_input(gs, net_pads, sizeof(net_pads), &disconnected)))
		{
			run_frame();
			netframe++;
			ggpo_advance_frame(gs);
			if (netframe % 60 == 0 && netframe >= 120)
			{
				const int f = (int)netframe - 70, k = (f / 60) & 15;	/* f % 60 == 50 */
				if (sum_frame[k] == f)
					printf("net: frame %d checksum %016llx (mode %u, %llu re-simulated frames, %llu rollbacks)\n", f,
						   (unsigned long long)sums[k], rd32(0x8c24a584), (unsigned long long)resims,
						   (unsigned long long)rollbacks);
				fflush(stdout);
			}
		}
		wait_next_frame();
	}
}

static void start(void)
{
	const char *e = getenv("M1_NET");
	unsigned lport = 0, rport = 0, player = 0;
	char host[64] = { 0 };
	if (sscanf(e, "%u,%u,%63[^:]:%u,%d", &lport, &player, host, &rport, &delay) < 4 || (player != 1 && player != 2))
		m1_stop("net: M1_NET=local_port,player(1|2),remote_ip:remote_port[,delay]");
	if (delay < 1)
		delay = 1;
	net_local_port = (int)player - 1;
	if (getenv("M1_NET_MENU_DELAY"))
		menu_delay = atoi(getenv("M1_NET_MENU_DELAY"));
	if (menu_delay < 1)
		menu_delay = 1;	/* lockstep needs at least one frame of input delay */
#ifdef _WIN32
	WSADATA wsa;
	if (WSAStartup(MAKEWORD(2, 2), &wsa))	/* GGPO expects the application to start Winsock */
		m1_stop("net: WSAStartup failed");
#endif
	if (getenv("M1_NET_RELAY"))
	{
		/* through the lobby server's relay (online.c): register this game port with the match's
		   token first; the relay then forwards GGPO's packets to the other player */
		char token[24] = "", id[12] = "";
		if (sscanf(getenv("M1_NET_RELAY"), "%23[0-9a-f],%11[0-9a-f]", token, id) == 2)
		{
			SOCKET s = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
			struct sockaddr_in me = { 0 }, relay = { 0 };
			me.sin_family = AF_INET;
			me.sin_port = htons((unsigned short)lport);
			relay.sin_family = AF_INET;
			relay.sin_port = htons((unsigned short)rport);
			inet_pton(AF_INET, host, &relay.sin_addr);
			if (s != INVALID_SOCKET && !bind(s, (struct sockaddr *)&me, sizeof(me)))
			{
				char reg[48];
				const int n = snprintf(reg, sizeof(reg), "SCR1 %s %s", token, id);
				for (int i = 0; i < 5; i++)
				{
					sendto(s, reg, n, 0, (struct sockaddr *)&relay, sizeof(relay));
					Sleep(40);
				}
				printf("net: registered with the relay %s:%u\n", host, rport);
			}
			if (s != INVALID_SOCKET)
				closesocket(s);
		}
	}
	GGPOSessionCallbacks cb = { 0 };
	cb.begin_game = cb_begin;
	cb.save_game_state = cb_save;
	cb.load_game_state = cb_load;
	cb.log_game_state = cb_log;
	cb.free_buffer = cb_free;
	cb.advance_frame = cb_advance;
	cb.on_event = cb_event;
	if (!GGPO_SUCCEEDED(ggpo_start_session(&gs, &cb, "soulcalibur", 2, sizeof(u16), (unsigned short)lport)))
		m1_stop("net: ggpo_start_session failed");
	ggpo_set_disconnect_timeout(gs, 5000);
	ggpo_set_disconnect_notify_start(gs, 1000);
	GGPOPlayer local = { sizeof(GGPOPlayer), GGPO_PLAYERTYPE_LOCAL, (int)player };
	GGPOPlayer remote = { sizeof(GGPOPlayer), GGPO_PLAYERTYPE_REMOTE, (int)(3 - player) };
	strncpy(remote.u.remote.ip_address, host, sizeof(remote.u.remote.ip_address) - 1);
	remote.u.remote.port = (unsigned short)rport;
	if (getenv("M1_NET_OPPONENT"))
		snprintf(peer_name, sizeof(peer_name), "%s", getenv("M1_NET_OPPONENT"));
	else
		snprintf(peer_name, sizeof(peer_name), "%s:%u", host, rport);
	if (!GGPO_SUCCEEDED(ggpo_add_player(gs, &local, &local_h)) || !GGPO_SUCCEEDED(ggpo_add_player(gs, &remote, &remote_h)))
		m1_stop("net: ggpo_add_player failed");
	ggpo_set_frame_delay(gs, local_h, menu_delay);	/* the session starts outside a fight */
	m1_net_active = 1;
	printf("net: player %u on port %u, peer %s:%u, input delay %d in fights, %d elsewhere\n", player, lport, host, rport,
		   delay, menu_delay);
	fflush(stdout);
#ifdef _WIN32
	driver_fiber = CreateFiberEx(64 << 10, 4u << 20, 0, driver, 0);
	if (!driver_fiber)
		m1_stop("net: CreateFiberEx failed");
#else
	if (!(driver_fiber = malloc(4u << 20)))
		m1_stop("net: no memory for the driver's stack");
	getcontext(&driver_uc);
	driver_uc.uc_stack.ss_sp = driver_fiber;
	driver_uc.uc_stack.ss_size = 4u << 20;
	driver_uc.uc_link = 0;
	makecontext(&driver_uc, driver, 0);
#endif
}

/* the scripted boot of a lobby match: Start through the title and notices, DOWN to VS BATTLE in
   the main menu (mode 11), Start; done once character select (mode 15) runs. Inputs depend only
   on the loop count since each mode began, so both sides run the same frames. Returns 1 while
   it runs. */
static int prelude_step(void)
{
	static u64 hooks, since;
	static u32 last = ~0u;
	const u32 mode = rd32(0x8c24a584);
	if (mode != last)
	{
		printf("net: boot, mode %u at loop %llu\n", mode, (unsigned long long)hooks);
		last = mode;
		since = hooks;
	}
	const u64 rel = hooks - since;
	u16 b = 0;
	if (mode == 15)
	{
		if (rel >= 2)
		{
			printf("net: boot done at loop %llu\n", (unsigned long long)hooks);
			fflush(stdout);
			return 0;
		}
	}
	else if (mode == 11)
	{
		if (rel >= 60 && rel < 64)
			b = 0x0020;	/* DOWN: VS BATTLE */
		else if (rel >= 100 && rel < 104)
			b = 0x0008;	/* Start */
		else if (rel > 900)
			online_return("The match could not be started.");
	}
	else if (rel >= 20 && rel % 40 < 4)
		b = 0x0008;	/* Start */
	if (hooks > 20000)
		online_return("The match could not be started.");
	net_pads[0] = b;
	net_pads[1] = 0;
	hooks++;
	return 1;
}

/* the boot after a lobby match (online.c online_return, M1_BACK): Start through the title and
   notices, unpaced and not drawn, until the main menu (mode 11) runs; then the player has it.
   Returns 1 while it runs. */
static int back_step(void)
{
	static u64 hooks, since;
	static u32 last = ~0u;
	const u32 mode = rd32(0x8c24a584);
	if (mode != last)
	{
		last = mode;
		since = hooks;
	}
	const u64 rel = hooks - since;
	if ((mode == 11 && rel >= 2) || hooks > 20000)
	{
		printf("online: main menu at loop %llu\n", (unsigned long long)hooks);
		fflush(stdout);
		return 0;
	}
	net_pads[0] = mode != 11 && rel >= 20 && rel % 40 < 4 ? 0x0008 : 0;	/* Start */
	net_pads[1] = 0;
	hooks++;
	return 1;
}

/* [game] unlock_all = 1 (M1_UNLOCKALL, config.c): offline, everything a complete save has, merged
   into the card's progress (records, points and anything already earned stay; nothing is taken
   away). Held every loop, so the card loading later does not lock it again; the game saves it to
   the card like any unlock. Values from a save with everything unlocked:
   - characters (0x8c336dfa + 4 * c: unlocked; 0x8c336df8 + 4 * c: 0 or 0xffff until picked, the
     NEW label): unlocked and picked, character 10 (none) left alone;
   - stages, Inferno and the extra modes, costumes (0x8c336e60/64/68, as online) and three flag
     sets (0x8c336e54/58/5c, set bit by bit by 0x8c0e1e1e, 0x8c0e1ec0 and 0x8c0e1d5e);
   - the Mission Battle and Art Gallery block ("CGMS") at 0x8c26cc60: the chapters reached
     (+0x10/+0x12/+0x16, raised one by one by 0x8c052d60), its four bit sets (+0x18 17 bits,
     +0x1c the gallery items, 465 bits of which 338 exist, with their count at +8 as 0x8c05256e
     keeps it, +0x58 20 bits, +0x5c the 82 missions), and each mission's two records (+0x78 and
     +0x208, 82 halfwords each: 0 = never played) at 1 at least. */
static void unlock_everything(void)
{
	for (u32 c = 1; c <= 20; c++)
	{
		const u32 a = 0x8c336df8u + 4 * c;
		if (c == 10)
			continue;
		if (rd16(a) == 0 || rd16(a) == 0xffff)
			wr16(a, 1);
		if (rd16(a + 2) == 0)
			wr16(a + 2, 1);
	}
	static const u32 masks[][2] = { { 0x8c336e54u, 0x0000000fu }, { 0x8c336e58u, 0x0000bbf6u }, { 0x8c336e5cu, 0x00657302u },
									{ 0x8c336e60u, 0x007f7300u }, { 0x8c336e64u, 0x0000007fu }, { 0x8c336e68u, 0x0037fbfeu } };
	for (unsigned i = 0; i < sizeof(masks) / sizeof(masks[0]); i++)
		if ((rd32(masks[i][0]) & masks[i][1]) != masks[i][1])
			wr32(masks[i][0], rd32(masks[i][0]) | masks[i][1]);
	const u32 g = 0x8c26cc60u;
	if (rd32(g) != 0x534d4743u)	/* "CGMS" (bytes): the block is set up */
		return;
	static const u16 chapters[][2] = { { 0x10, 9 }, { 0x12, 16 }, { 0x16, 9 } };
	for (unsigned i = 0; i < 3; i++)
		if ((short)rd16(g + chapters[i][0]) < (short)chapters[i][1])
			wr16(g + chapters[i][0], chapters[i][1]);
	/* the bit sets: offset, words, then each word's bits */
	static const u32 sets[][16] = {
		{ 0x18, 1, 0x0001ffffu },
		{ 0x1c, 11, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu, 0xffffffffu,
		  0xffffffffu, 0xffffffffu, 0x0003ffffu },
		{ 0x58, 1, 0x000fffffu },
		{ 0x5c, 3, 0xffffffffu, 0xffffffffu, 0x0003ffffu },
	};
	for (unsigned s = 0; s < 4; s++)
		for (u32 w = 0; w < sets[s][1]; w++)
		{
			const u32 a = g + sets[s][0] + 4 * w;
			if ((rd32(a) & sets[s][2 + w]) != sets[s][2 + w])
				wr32(a, rd32(a) | sets[s][2 + w]);
		}
	u32 items = 0;	/* the gallery count, as setting each item's bit one by one keeps it */
	for (u32 w = 0; w < 15; w++)
	{
		u32 v = rd32(g + 0x1c + 4 * w);
		if (w == 14)
			v &= 0x1ffffu;	/* 465 bits */
		for (; v; v &= v - 1)
			items++;
	}
	if (rd16(g + 8) != items)
		wr16(g + 8, (u16)items);
	for (u32 m = 0; m < 82; m++)
	{
		if (rd16(g + 0x78 + 2 * m) == 0)
			wr16(g + 0x78 + 2 * m, 1);
		if (rd16(g + 0x208 + 2 * m) == 0)
			wr16(g + 0x208 + 2 * m, 1);
	}
}

void netplay_hook(SH4 *c)
{
	(void)c;
	{
		/* M1_TEST_P2KO=1 (tests): in fights, player 1 keeps full life and player 2 a sliver, so a
		   scripted arcade run wins its rounds and goes through the stages; mode changes logged */
		static int ko = -1;
		static u64 loops;
		static u32 last_mode = ~0u;
		if (ko < 0)
			ko = getenv("M1_TEST_P2KO") != 0;
		if (ko)
		{
			const u32 mode = rd32(0x8c24a584);
			if (mode != last_mode)
			{
				u64 render_count(void);
				printf("test: mode %u at loop %llu, render %llu\n", mode, (unsigned long long)loops, (unsigned long long)render_count());
				fflush(stdout);
				last_mode = mode;
			}
			if (mode == 1)
			{
				/* player 1 full, player 2 a sliver: player 1 wins every round, on time if not
				   before (writing 0 does not end a round; the KO check runs on hits) */
				loops++;
				wr32(0x8c2526ac, 0x43700000u);	/* g_p1_life = 240.0 */
				wr32(0x8c25ad88, 0x3f800000u);	/* g_p2_life = 1.0 */
			}
		}
	}
	{
		/* M1_TEST_STAGE=n (tests): the stage chosen at stage select is n (the stage name table
		   0x8c21ae6c: 9 City of Water, 12 Water Labyrinth...), held during character select */
		static int stage = -2;
		if (stage == -2)
			stage = getenv("M1_TEST_STAGE") ? atoi(getenv("M1_TEST_STAGE")) : -1;
		if (stage >= 0 && rd32(0x8c24a584) == 15)
		{
			wr32(0x8c25b8bcu, (u32)stage);
			wr32(0x8c25b8c0u, (u32)stage);
			wr32(0x8c25bc88u, (u32)stage);
		}
	}
	static int on = -1, back;
	if (on < 0)
	{
		back = getenv("M1_NET") == 0 && getenv("M1_BACK") != 0;
		if (back)
		{
			m1_net_active = 1;	/* the pads from net_pads */
			m1_resim = 1;		/* not drawn, not paced, silent */
		}
		on = getenv("M1_NET") != 0;
		prelude = on && getenv("M1_NET_PRELUDE") != 0;
		if (prelude)
		{
			m1_net_active = 1;	/* both ports from net_pads, and the lobby entry hidden */
			m1_resim = 1;		/* not drawn, not paced, silent */
			video_title("starting the match");
		}
	}
	if (back && !back_step())
	{
		back = 0;
		m1_net_active = 0;
		m1_resim = 0;
	}
	/* The game's own VIBRATION setting (Options, Controller Setting; per player at 0x8c1f7680 +
	   0x34 * player, 0 YES, 1 NO, NO in the disc's data and on every card saved before the port had
	   a Jump Pack, maple.c). Offline with [pad] rumble above 0: YES until the main menu (mode 11)
	   first runs, over the card's value, so it starts on every boot; a change in the menu then
	   holds for that session. Online: YES on both sides every loop (the same on both); each
	   player's [pad] rumble decides whether their own controller vibrates. */
	{
		int video_rumble_strength(void);
		static int vib_boot = 1;
		if (on)
			wr32(0x8c1f7680u, 0), wr32(0x8c1f76b4u, 0);
		else if (vib_boot)
		{
			if (rd32(0x8c24a584) == 11)
				vib_boot = 0;
			else if (video_rumble_strength() > 0)
				wr32(0x8c1f7680u, 0), wr32(0x8c1f76b4u, 0);
		}
	}
	if (!on)
	{
		static int unlock = -1;	/* [game] unlock_all, see unlock_everything */
		if (unlock < 0)
			unlock = getenv("M1_UNLOCKALL") && atoi(getenv("M1_UNLOCKALL")) && !back && !m1_net_active;
		if (unlock)
			unlock_everything();
		return;
	}
	{
		/* Online matches have no memory card (maple.c: both sides must run the same game), so
		   the game starts with a new player's roster: one row of characters. Both sides get
		   everything unlocked instead, the same on both, never from either player's card: each
		   character's record at 0x8c336dfa + 4 * c (above 0: unlocked, character 10 has none),
		   stages (0x8c336e60), Inferno and the extra modes (0x8c336e64), costumes (0x8c336e68).
		   Written every loop from the first one, before character select builds its roster. */
		for (u32 c = 1; c <= 20; c++)
			wr32(0x8c336df8u + 4 * c, c == 10 ? 0x0000ffffu : 0x00010001u);
		wr32(0x8c336e60u, 0x007f7300u);
		wr32(0x8c336e64u, 0x0000007fu);
		wr32(0x8c336e68u, 0x0037fbfeu);
	}
	static int booting = 1;
	if (prelude && booting)
	{
		if (prelude_step())
			return;
		booting = 0;
		m1_resim = 0;
	}
	if (!driver_fiber)
		start();
	to_driver();	/* back here when the driver runs the next frame */
}

void netplay_report(FILE *f)
{
	if (gs)
		fprintf(f, "net: %llu frames, %llu rollbacks, %llu re-simulated frames\n", (unsigned long long)netframe,
				(unsigned long long)rollbacks, (unsigned long long)resims);
}
