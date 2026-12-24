/* Floodlight Eleven: teams, menus, cup */
#include "game.h"
const u16 colours[10] = { 0x0EEE, 0x0222, 0x022E, 0x0E62, 0x04EE, 0x02A2, 0x0C4A, 0x028E, 0x0EC6, 0x0428 };	/* white black red blue yellow green purple orange sky maroon */
enum { WH, BK, RD, BL, YL, GN, PU, OR, SK, MA };
/* invented towns; any likeness to a real club is chance */
const Team teams[NTEAMS] = {
	{ "HARROWICK", "HAR", 0, RD, WH, BL, RD, WH, 4, 5, 4 }, { "COPPERVALE", "COP", 1, OR, BK, BK, OR, WH, 3, 4, 4 }, { "SALTMERE", "SAL", 2, SK, WH, WH, SK, MA, 4, 3, 3 }, { "PINEFORD", "PIN", 0, GN, YL, WH, GN, OR, 3, 3, 4 },
	{ "IRONHOLT", "IRO", 1, WH, BK, BK, WH, YL, 2, 3, 5 }, { "FOXMOOR", "FOX", 0, YL, RD, RD, YL, BL, 5, 3, 2 }, { "DUNMARSH", "DUN", 2, MA, SK, SK, MA, WH, 3, 3, 3 }, { "LANTERN BAY", "LAN", 0, PU, WH, WH, PU, YL, 4, 4, 3 },
	{ "OAKSPIRE", "OAK", 0, WH, BL, BL, WH, RD, 3, 5, 3 }, { "RIVERGATE", "RIV", 1, BL, WH, WH, BL, OR, 4, 4, 4 }, { "STORMHAVEN", "STO", 2, BK, YL, BK, YL, WH, 5, 4, 3 }, { "ASHCOMBE", "ASH", 1, GN, WH, GN, WH, PU, 2, 4, 3 },
	{ "KESTREL ROW", "KES", 0, OR, WH, WH, OR, BL, 4, 2, 3 }, { "MILLSTREAM", "MIL", 2, RD, YL, YL, RD, SK, 2, 2, 3 }, { "GREYCLIFF", "GRE", 1, SK, BL, BL, SK, WH, 3, 2, 2 }, { "THORNBECK", "THO", 0, MA, YL, MA, YL, WH, 2, 3, 2 } };
static const char *const NAMES[48] = { "HOLLOW", "PIKE", "TARN", "MOSS", "BRAMBLE", "QUILL", "STOAT", "FENN", "LARCH", "GRITT", "WICK", "SORREL", "DRAKE", "OXBOW", "THISTLE", "RUDD", "CINDER", "VOLE", "MARLOW", "BECK", "HEMP", "SKERRY", "TUFT", "GANNET",
	"BIRCH", "FLINT", "OSPREY", "TILLER", "CROFT", "SEDGE", "WHIN", "PLOVER", "ANVIL", "HAZEL", "KNOT", "REEVE", "COBB", "SWIFT", "TEASEL", "YARROW", "DUNN", "PERCH", "STILE", "GORSE", "LYNCH", "ROOK", "SPINNEY", "TWILL" };
const char *pname(u8 t, u8 n) { return NAMES[(t * 11 + n * 5 + (t & 3)) % 48]; }
static u16 dark(u16 c) { return ((c & 14) * 5 >> 3 & 14) | ((c >> 4 & 14) * 5 >> 3 & 14) << 4 | ((c >> 8 & 14) * 5 >> 3 & 14) << 8; }
void kitraw(u16 *p, const Team *t, u8 alt) {
	static const u16 base[16] = { 0, 0x400, 0x8AE, 0x46A, 0x458, 0x224, 0, 0, 0, 0, 0, 0, 0xEEE, 0x4CE, 0x024, 0x242 }; for (u8 i = 0; i < 16; i++) p[i] = base[i];
	u16 s = colours[alt ? t->alt : t->shirt], r = colours[alt && t->trim == t->alt ? t->shirt : t->trim], h = colours[alt ? t->alt : t->shorts]; p[6] = s; p[7] = dark(s); p[8] = r; p[9] = h; p[10] = dark(h); p[11] = colours[alt ? t->alt : t->socks];
}
void kit(u16 *p, u8 t, u8 alt) { kitraw(p, &teams[t], alt); }
#define W ATTR(3, 1)
#define Y (ATTR(3, 1) + 64)
static u8 len(const char *s) { u8 n = 0; while (s[n]) n++; return n; }
static void mid(u8 y, const char *s, u16 a) { text(20 - (len(s) >> 1), y, s, a); }
static void backdrop(void) {
	screen(0); clear_a(); nspr = 0; scroll_x = scroll_y = 0; frame(); load(V_TITLE, title_t, TITLE_TILES);
	for (u8 y = 0; y < 28; y++) { __asm__ volatile("move.w #0x2700,%sr"); vaddr(PLANE_B + (y << 7)); for (u8 x = 0; x < 40; x++) VDP_D = title_m[y * 40 + x]; __asm__ volatile("move.w #0x2000,%sr"); }
	for (u8 i = 0; i < 16; i++) pal_to[i] = pal_title[i]; kit(pal_to + 16, M.t[0], 0); kit(pal_to + 32, M.t[1], 0);
	static const Team k = { "", "", 0, PU, PU, BK, PU, BK, 0, 0, 0 }; kitraw(pal_to + 48, &k, 0); frame(); screen(1);
}
void title_screen(void) {
	backdrop(); mid(20, "PRESS START", Y); mid(25, "AN ORIGINAL HOMEBREW GAME", W); fade(1); music(1);
	for (u16 n = 0;; n++) {
		if (!(n & 31)) { if (n & 32) box(10, 20, 20, 1, 0); else mid(20, "PRESS START", Y); } frame(); if ((hit[0] | hit[1]) & (START | A_ | B_ | C_)) { sfx(S_OK); return; }
		if (n > 1500) { M.human[0] = M.human[1] = 0; M.cup = 0; M.t[0] = rn(16); do M.t[1] = rn(16); while (M.t[1] == M.t[0]); u8 l = M.len; M.len = 0; fade(0); match(); M.len = l; backdrop(); mid(25, "AN ORIGINAL HOMEBREW GAME", W); fade(1); music(1); n = 0; }
	}
}
static void panel(u8 x, u8 y, u8 w, u8 h) { box(x, y, w, h, ATTR(3, 0) | T_DARK); }
static s8 menu(const char *head, const char *const *it, u8 n, u8 sel, void (*val)(u8, char *)) {
	/* returns the choice, or -1 for back; left and right are passed on as 16 | choice and 32 | choice */
	box(0, 13, 40, 15, 0); panel(6, 13, 28, 15); mid(14, head, Y); char l[30];
	for (;;) {
		for (u8 i = 0; i < n; i++) { char *p = l; *p++ = i == sel ? '>' : ' '; *p++ = ' '; const char *s = it[i]; while (*s) *p++ = *s++; if (val) { while (p < l + 14) *p++ = ' '; val(i, p); p = l + len(l); } while (p < l + 25) *p++ = ' '; *p = 0; text(8, 16 + i * 2, l, i == sel ? Y : W); }
		frame(); u8 h = hit[0] | hit[1]; if (h & UP) { sel = sel ? sel - 1 : n - 1; sfx(S_MOVE); } if (h & DOWN) { sel = sel + 1 < n ? sel + 1 : 0; sfx(S_MOVE); }
		if (val && h & (LEFT | RIGHT)) { sfx(S_MOVE); return (h & LEFT ? 16 : 32) | sel; } if (h & (A_ | C_ | START)) { sfx(S_OK); return sel; } if (h & B_) { sfx(S_MOVE); return -1; }
	}
}
static void stars(u8 x, u8 y, const char *n, u8 v) { char b[12]; char *p = b; while (*n) *p++ = *n++; *p++ = ' '; for (u8 i = 0; i < 5; i++) *p++ = i < v ? '*' : '-'; *p = 0; text(x, y, b, W); }
static void show_team(u8 s, const char *who) {
	u8 x = s ? 22 : 3; const Team *t = &teams[M.t[s]]; panel(x, 13, 15, 15); text(x + 1, 14, who, Y); text(x + 1, 16, t->name, W); stars(x + 1, 22, "PACE ", t->pace); stars(x + 1, 24, "SKILL", t->skill); stars(x + 1, 26, "GUARD", t->guard);
}
static u8 pick(u8 s, const char *who, u8 other) {	/* 1 = chosen, 0 = back */
	u8 an = 0; show_team(s, who);
	for (;;) {
		u8 h = s && M.human[1] ? hit[1] | (hit[0] & 0) : hit[0]; if (!M.human[s]) h = hit[0];
		if (h & (LEFT | UP)) { do M.t[s] = (M.t[s] + 15) & 15; while (M.t[s] == other); goto ch; } if (h & (RIGHT | DOWN)) { do M.t[s] = (M.t[s] + 1) & 15; while (M.t[s] == other); ch: sfx(S_MOVE); show_team(s, who); kit(pal + 16 + s * 16, M.t[s], 0); }
		an++; for (u8 k = 0; k <= s; k++) { const Team *t = &teams[M.t[k]]; u16 f = ((t->pat * 3 + M.t[k] % 3) * NFRAMES + F_RUN + (k == s ? (an >> 2) % 6 : 0)) * 5 + 3; dma(players_t + (u32)f * 384, (V_TITLE + TITLE_TILES + k * 12) << 5, 192, 2); sprite(k ? 224 : 72, 140, 11, ATTR(1 + k, 1) | (V_TITLE + TITLE_TILES + k * 12)); }
		frame(); if (h & (A_ | C_ | START)) { sfx(S_OK); return 1; } if (h & B_) { sfx(S_MOVE); return 0; }
	}
}
static const char *const LEN[3] = { "2 MINUTES", "3 MINUTES", "5 MINUTES" }, *const LEV[3] = { "SUNDAY", "SEMI-PRO", "TOP FLIGHT" };
static void optval(u8 i, char *p) { const char *s = i == 0 ? LEN[M.len] : i == 1 ? LEV[M.level] : ""; while (*s) *p++ = *s++; *p = 0; }
static void options(void) { static const char *const it[] = { "EACH HALF", "OPPONENTS", "DONE" }; u8 sel = 0; for (;;) { s8 r = menu("OPTIONS", it, 3, sel, optval); if (r < 0 || r == 2) return; sel = r & 15; s8 d = r & 16 ? 2 : 1; if (sel == 0) M.len = (M.len + d) % 3; if (sel == 1) M.level = (M.level + d) % 3; } }
static void howto(void) {
	box(0, 0, 40, 28, 0); panel(2, 0, 36, 28); mid(1, "HOW TO PLAY", Y); static const char *const s[] = { "WITH THE BALL", "A  PASS THE WAY YOU ARE FACING", "B  HOLD FOR POWER, LET GO TO SHOOT", "   UP OR DOWN PICKS A CORNER", "   AND BENDS THE BALL IN FLIGHT", "WITHOUT THE BALL", "A  SWITCH PLAYER", "B  SLIDING TACKLE - TIME IT WELL", "   RUN INTO THE BALL TO WIN IT", "KEEPER HOLDING THE BALL", "A  THROW IT OUT   B  KICK IT LONG", "START  PAUSE" };
	for (u8 i = 0; i < 12; i++) text(4, 3 + i * 2, s[i], i == 0 || i == 5 || i == 9 ? Y : W); do frame(); while (!((hit[0] | hit[1]) & (START | A_ | B_ | C_))); sfx(S_OK); clear_a();
}
static u8 cupt[8];
static void cup(void) {
	static const char *const RN[3] = { "QUARTER-FINALS", "SEMI-FINALS", "THE FINAL" }; u8 me = M.t[0], n = 8, r = 0; cupt[0] = me;
	for (u8 i = 1; i < 8; i++) { u8 t, k; do { t = rn(16); for (k = 0; k < i && cupt[k] != t; k++) ; } while (k < i); cupt[i] = t; }
	for (;;) {
		backdrop(); panel(4, 2, 32, 24); mid(3, "THE LANTERN CUP", Y); mid(5, RN[r], W); u8 opp = 0;
		for (u8 i = 0; i < n; i += 2) { u8 y = 8 + i * 2; u8 mine = cupt[i] == me || cupt[i + 1] == me; if (mine) opp = cupt[i] == me ? cupt[i + 1] : cupt[i]; const char *a = teams[cupt[i]].name; text(18 - len(a), y, a, mine ? Y : W); text(19, y, "V", W); text(21, y, teams[cupt[i + 1]].name, mine ? Y : W); }
		mid(24, "PRESS START", Y); fade(1); if (!r) music(1); do frame(); while (!(hit[0] & (START | A_ | C_))); sfx(S_OK); fade(0);
		M.t[0] = me; M.t[1] = opp; M.human[0] = 1; M.human[1] = 0; M.cup = 1; match(); u8 won = M.decided && M.score[0] > M.score[1];
		for (u8 i = 0; i < n; i += 2) { u8 a = cupt[i], c = cupt[i + 1]; if (a == me || c == me) cupt[i >> 1] = won ? me : opp; else { u8 sa = teams[a].pace + teams[a].skill + teams[a].guard, sc = teams[c].pace + teams[c].skill + teams[c].guard; cupt[i >> 1] = rn(sa + sc) < sa ? a : c; } }
		if (!won || n == 2) { backdrop(); panel(4, 14, 32, 9); if (won) { mid(15, "CUP WINNERS!", Y); mid(17, teams[me].name, W); mid(19, "THE LANTERN CUP IS YOURS", W); cheer(127); } else { mid(16, "OUT OF THE CUP", Y); mid(18, RN[r], W); } music(1); fade(1); u16 k = 0; do { frame(); if (won) { u16 f = (teams[me].pat * 3 * NFRAMES + F_CHEER + (k >> 4 & 1)) * 5 + 4; dma(players_t + (u32)f * 384, (V_TITLE + TITLE_TILES) << 5, 192, 2); for (u8 i = 0; i < 7; i++) sprite(52 + i * 32, 184 - ((k >> 3) + i & 1) * 3, 11, ATTR(1, 1) | (V_TITLE + TITLE_TILES)); } k++; } while (k < 90 || !(hit[0] & (START | A_ | C_))); M.cup = 0; fade(0); return; }
		n >>= 1; r++;
	}
}
int main(void) {
	static const char *const it[] = { "ONE PLAYER", "TWO PLAYERS", "LANTERN CUP", "WATCH A MATCH", "HOW TO PLAY", "OPTIONS" }; md_init(); M.t[0] = 0; M.t[1] = 8; M.len = 0; M.level = 1; u8 sel = 0;
	for (;;) {
		title_screen();
menu_:	for (;;) {
			s8 r = menu("MAIN MENU", it, 6, sel, 0); box(0, 13, 40, 15, 0); if (r < 0) break; sel = r; if (r == 5) { options(); continue; } if (r == 4) { howto(); continue; }
			M.human[0] = r != 3; M.human[1] = r == 1; M.cup = 0; clear_a();
			if (r == 2) { if (pick(0, "YOUR TEAM", 255)) { fade(0); cup(); backdrop(); music(1); fade(1); } else clear_a(); continue; }
			for (;;) { box(0, 12, 40, 16, 0); if (M.t[1] == M.t[0]) M.t[1] = (M.t[1] + 1) & 15; if (!pick(0, r == 3 ? "HOME" : "PLAYER 1", 255)) { clear_a(); goto menu_; } if (M.t[1] == M.t[0]) M.t[1] = (M.t[1] + 1) & 15; kit(pal + 32, M.t[1], 0); if (pick(1, r == 1 ? "PLAYER 2" : r == 3 ? "AWAY" : "OPPONENT", M.t[0])) break; }
			fade(0); match(); backdrop(); music(1); fade(1);
		}
	}
}
