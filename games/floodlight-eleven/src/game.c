/* Floodlight Eleven: the match */
#include "game.h"
#define L 72
#define R 888
#define T 112
#define BT 448
#define CX 480
#define CY 280
#define MOUTH 40
#define BAR 26
typedef struct { s32 x, y; s16 px, py, vx, vy, tx, ty; u8 dir, nd, ndt, st, t, an, look, team, cool, card; u16 want, have; s16 base; } __attribute__((aligned(64))) P;	/* 64 bytes, so that indexing is a shift */
enum { OK, KICK, SLIDE, DOWNED, HEADER, DIVE, HOLDB, THROWIN, CHEER, OFF };
static P pl[22]; static u8 ord[23];
static struct { s32 x, y, z; s16 vx, vy, vz, px, py, pz, spin; s8 own; u8 last, lastp, lob; } b;
Match M; u16 dbg[16];
static s8 side[2], ctl[2], recv; static u8 near_[2], second[2], half, mode, dead, rteam, taker, charge[2], anyf, kickk; static s16 rx, ry, mt; static u32 clk; static s16 camx, camy, mapcol; static u8 over, golden;
enum { PLAY, STOP, WALK, READY_, GOAL, ENDHALF }; enum { KO, THROW, CORNER, GKICK, FREE, PEN };
static const s16 UX[8] = { 0, 181, 256, 181, 0, -181, -256, -181 }, UY[8] = { -256, -181, 0, 181, 256, 181, 0, -181 };
static const u8 D8[16] = { 8, 0, 4, 8, 6, 7, 5, 8, 2, 1, 3, 8, 8, 8, 8, 8 };	/* pad to heading */
/* places in 4-4-2: distance from own goal and from the top line, in 1/128 */
static const u8 FX[11] = { 3, 26, 21, 21, 26, 58, 50, 50, 58, 84, 88 }, FY[11] = { 64, 18, 48, 80, 110, 16, 48, 80, 112, 46, 82 };
static s16 dist(s16 dx, s16 dy) { dx = iabs(dx); dy = iabs(dy); return dx > dy ? dx + (dy >> 2) + (dy >> 3) : dy + (dx >> 2) + (dx >> 3); }
static u8 head(s16 dx, s16 dy) {
	s16 ax = iabs(dx), ay = iabs(dy); if (ax > ay + ay + (ay >> 1)) return dx > 0 ? 2 : 6; if (ay > ax + ax + (ax >> 1)) return dy > 0 ? 4 : 0;
	return dx > 0 ? (dy > 0 ? 3 : 1) : (dy > 0 ? 5 : 7);
}
#define TM(i) ((i) > 10)
static s16 base_speed(P *p, u8 i) { s16 s = 300 + teams[M.t[p->team]].pace * 14 + ((i * 7 + M.t[p->team]) & 15); if (!M.human[p->team] && M.human[!p->team]) s += (s16)M.level * 22 - 52; return s; }
static inline s16 speed(P *p, u8 i) { return b.own == i ? p->base - (M.human[p->team] ? p->base >> 5 : p->base >> 3) : p->base; }	/* a person dribbles nearly at full pace */
static void face(P *p, u8 d) { if (d == p->dir) { p->ndt = 0; return; } if (d == p->nd) { if (++p->ndt > 2) { p->dir = d; p->ndt = 0; } } else { p->nd = d; p->ndt = 0; } }
static void go(P *p, u8 i, s16 tx, s16 ty, s16 sp) {
	s16 dx = tx - p->px, dy = ty - p->py, d = dist(dx, dy);
	if (d < 4) { p->vx = p->vy = 0; return; }
	if (d < 14) sp >>= 1;
	p->vx = divs((s32)dx * sp, d); p->vy = divs((s32)dy * sp, d); p->vy -= p->vy >> 3; face(p, head(dx, dy));
}
static void steer(P *p, u8 d, s16 sp) { p->vx = (s32)UX[d] * sp >> 8; p->vy = (s32)UY[d] * sp >> 8; p->vy -= p->vy >> 3; p->dir = d; }
static s16 nearest_opp(u8 team, s16 x, s16 y) { s16 m = 999; P *p = &pl[team ? 0 : 11]; for (u8 i = 0; i < 11; i++, p++) if (p->st != OFF) { s16 d = dist(p->px - x, p->py - y); if (d < m) m = d; } return m; }
static void state(P *p, u8 s, u8 t) { p->st = s; p->t = t; }
static void ball_go(u8 i, s16 vx, s16 vy, s16 vz) {
	b.own = -1; b.vx = vx; b.vy = vy; b.vz = vz; b.last = TM(i); b.lastp = i; b.spin = 0; pl[i].cool = 14; recv = -1; if (b.z < 256) b.z = 256;
}
static void kick_to(u8 i, s16 tx, s16 ty, s16 sp, s16 vz) {
	s16 dx = tx - px8(b.x), dy = ty - px8(b.y), d = dist(dx, dy); if (d < 1) d = 1; pl[i].dir = head(dx, dy);
	ball_go(i, divs((s32)dx * sp, d), divs((s32)dy * sp, d), vz); if (pl[i].st != THROWIN) state(&pl[i], KICK, 12);
}
static u8 best_pass(u8 i, u8 d) {	/* d = 8: the computer looks everywhere for the best ball */
	u8 me = TM(i) * 11, best = 255; s16 bs = 9999; P *p = &pl[i];
	for (u8 k = me + 1; k < me + 11; k++) if (k != i && pl[k].st != OFF) {
		s16 dx = pl[k].px - p->px, dy = pl[k].py - p->py, ds = dist(dx, dy), c; if (ds < 36 || ds > 330) continue;
		if (d < 8) { s16 al = ((s32)dx * UX[d] + (s32)dy * UY[d]) >> 8, pe = iabs(((s32)dx * UY[d] - (s32)dy * UX[d]) >> 8); if (al < 16 || pe > al + 20) continue; c = al + pe * 2 + (pe >> 1); }
		else { c = 200 - (side[TM(i)] > 0 ? dx : -dx) + (ds >> 2) + (rnd() & 63); if (c - 120 >= bs) continue; s16 o = nearest_opp(TM(i), pl[k].px, pl[k].py); c -= o > 60 ? 120 : o * 2; if (o < 18) c += 150; }
		if (c < bs) { bs = c; best = k; }
	}
	return best;
}
static void pass(u8 i, u8 d) {
	u8 k = best_pass(i, d); if (d == 8 && k == 255) d = pl[i].dir;
	if (k == 255) { s16 x = pl[i].px + (UX[d] >> 1), y = pl[i].py + (UY[d] >> 1); kick_to(i, x, y, 900, 120); }
	else {
		P *q = &pl[k]; s16 ds = dist(q->px - pl[i].px, q->py - pl[i].py), sp = (ds << 2) + 420, t = ds >> 2, lob = 0, e = 22 - teams[M.t[TM(i)]].skill * 4;
		if (t > 40) t = 40; if (sp > 1500) { sp = 1350; lob = 520; }
		s16 x = q->px + (s16)((s32)q->vx * t >> 8) + rn(e) - (e >> 1), y = q->py + (s16)((s32)q->vy * t >> 8) + rn(e) - (e >> 1);
		kick_to(i, x, y, sp, lob); recv = k; if (M.human[TM(i)]) ctl[TM(i)] = k;
	}
	sfx(S_PASS);
}
static u8 froze[2];	/* a keeper who has guessed at a penalty */
static void shoot(u8 i, u8 ch, u8 d, u8 cpu) {	/* ch 0-32 */
	u8 t = TM(i); s16 gx = side[t] > 0 ? R : L, dx = iabs(gx - pl[i].px), sk = teams[M.t[t]].skill, e, y; s16 sp = 1050 + ch * 24, vz = 150 + ch * 15;
	if (!cpu && !(dx < 330 && (d == 8 || UX[d] * side[t] > 0 || (!UX[d] && dx < 180) || dx < 100))) {	/* clear it long */
		if (d == 8) d = pl[i].dir; kick_to(i, pl[i].px + UX[d], pl[i].py + UY[d], 900 + ch * 20, 300 + ch * 18); sfx(S_KICK); return;
	}
	e = 14 + (dx >> 3) - sk * 4 + (ch >> 1); if (e < 6) e = 6;
	if (cpu) { y = CY + (rnd() & 1 ? 30 : -30); if (M.human[!t]) e += (2 - M.level) * 12; }
	else y = CY + (d == 8 || !UY[d] ? (s16)rn(24) - 12 : UY[d] > 0 ? 30 : -30);
	if (froze[!t]) e >>= 1; y += (s16)rn(e * 2) - e; kick_to(i, gx + side[t] * 10, y, sp, vz); M.shots[t]++; sfx(S_KICK); cheer(20);
}
static void restart(u8 kind, u8 team, s16 x, s16 y) { mode = STOP; kickk = kind; rteam = team; rx = x; ry = y; dead = 45; b.own = -1; recv = -1; charge[0] = charge[1] = 0; }
static void message(const char *s) { text(20 - (({ u8 n = 0; while (s[n]) n++; n; }) >> 1), 8, s, ATTR(3, 1) + 64); mt = 80; }
static void unmessage(void) { box(0, 8, 40, 3, 0); }
static char buf[41];
static void hud(void) {
	char *p = buf; const char *s = teams[M.t[0]].abbr; while (*s) *p++ = *s++; *p++ = ' '; p = num(p, M.score[0]); *p++ = '-'; p = num(p, M.score[1]); *p++ = ' '; s = teams[M.t[1]].abbr; while (*s) *p++ = *s++; *p = 0; text(2, 1, buf, ATTR(3, 1));
}
static void clock_(void) { u16 m = (clk >> 8) / 60 + (half ? 45 : 0); if (golden) m = 90 + (clk >> 8) / 60; char *p = buf; if (m < 10) *p++ = ' '; p = num(p, m); *p++ = '\''; *p = 0; text(35, 1, buf, ATTR(3, 1)); dbg[1] = m; }
static u16 minute(void) { return (clk >> 8) / 60 + (golden ? 91 : half ? 46 : 1); }
static void goal(u8 t) {
	M.score[t]++; dbg[2 + t] = M.score[t]; u8 who = b.lastp; u8 own = TM(who) != t; mode = GOAL; dead = 170; b.last = t; sfx(S_NET); cheer(127); hud();
	if (M.scorers < 12) { M.goal[M.scorers].team = t; M.goal[M.scorers].who = who; M.goal[M.scorers++].min = minute(); }
	unmessage(); message(own ? "OWN GOAL!" : "GOAL!"); const char *s = pname(M.t[TM(who)], who - TM(who) * 11); char *p = buf; p = num(p, who - TM(who) * 11 + 1); *p++ = ' '; while (*s) *p++ = *s++; *p = 0; text(20 - ((p - buf) >> 1), 10, buf, ATTR(3, 1));
	for (u8 i = 0; i < 11; i++) if (pl[t * 11 + i].st != OFF) state(&pl[t * 11 + i], own ? OK : CHEER, 160);
	rteam = !t;
}
static void foul(u8 by, u8 on) {
	u8 t = TM(by); M.fouls[t]++; dbg[6]++; sfx(S_WHISTLE); state(&pl[on], DOWNED, 60); s16 x = pl[on].px, y = pl[on].py; s16 gx = side[!t] > 0 ? R : L;
	const char *m = "FREE KICK";
	if (iabs(gx - x) < 112 && iabs(y - CY) < 118) { restart(PEN, !t, gx - side[!t] * 78, CY); m = "PENALTY!"; cheer(60); } else restart(FREE, !t, x, y);
	unmessage(); message(m);
	if (!rn(4)) { M.cards[t]++; if (pl[by].card && by % 11) { state(&pl[by], OFF, 0); message("SECOND YELLOW - OFF!"); if (ctl[t] == by) ctl[t] = -1; } else { pl[by].card = 1; text(14, 10, "YELLOW CARD", ATTR(3, 1) + 64); } }
}
static void ball_out(void) {
	s16 x = b.px, y = b.py; u8 t = b.last;
	if (y < T || y > BT) { sfx(S_WHISTLE); restart(THROW, !t, x < L + 8 ? L + 8 : x > R - 8 ? R - 8 : x, y < T ? T - 2 : BT + 2); return; }
	u8 def = (x < L) == (side[0] > 0) ? 0 : 1; s16 gx = x < L ? L : R; s8 in = x < L ? 1 : -1;
	if (iabs(y - CY) < MOUTH && b.pz < BAR) { goal(!def); return; }
	sfx(S_WHISTLE); if (t == def) { restart(CORNER, !def, gx + in * 3, y < CY ? T + 3 : BT - 3); unmessage(); message("CORNER"); dbg[7]++; } else { restart(GKICK, def, gx + in * 40, CY + (y < CY ? -30 : 30)); cheer(14); }
}
static void ball_move(void) {
	if (b.own >= 0) {
		P *p = &pl[b.own]; static const u8 roll[8] = { 9, 10, 12, 13, 13, 12, 10, 9 };
		if (p->st == HOLDB) { b.x = p->x; b.y = p->y + 256; b.z = 12 << 8; }
		else { s16 r = p->vx | p->vy ? roll[anyf >> 2 & 7] : 8; s32 x = p->x + UX[p->dir] * r, y = p->y + (UY[p->dir] * r * 3 >> 2) + 256; b.x += (x - b.x) >> 1; b.y += (y - b.y) >> 1; b.z = 0; }
		b.vx = p->vx; b.vy = p->vy; b.last = TM(b.own); b.lastp = b.own;
	} else {
		s16 ox = b.px; b.x += b.vx; b.y += b.vy; b.z += b.vz; b.vy += b.spin; b.spin -= b.spin >> 4;
		if (b.z <= 0) { b.z = 0; if (b.vz < -160) { b.vz = -b.vz * 9 >> 4; } else b.vz = 0; b.vx -= b.vx >> 6; b.vy -= b.vy >> 6; } else { b.vz -= 34; b.vx -= b.vx >> 8; b.vy -= b.vy >> 8; }
		if (iabs(b.vx) < 12) b.vx = 0; if (iabs(b.vy) < 12) b.vy = 0;
		s16 nx = px8(b.x), ny = px8(b.y), nz = px8(b.z), dy = iabs(ny - CY);	/* woodwork */
		if (mode == PLAY && ((ox >= L && nx < L) || (ox <= R && nx > R)) && ((nz < BAR + 2 && dy >= MOUTH - 2 && dy <= MOUTH + 2) || (dy < MOUTH && nz >= BAR - 1 && nz <= BAR + 2))) { b.vx = -(b.vx >> 1); b.vy += (s16)rn(400) - 200; b.x = (s32)(nx < L ? L + 2 : R - 2) << 8; sfx(S_POST); cheer(70); dbg[8]++; }
	}
	if (mode == GOAL) { s32 lo = (s32)(CY - MOUTH + 3) << 8, hi = (s32)(CY + MOUTH - 3) << 8; b.vx -= b.vx >> 3; b.vy -= b.vy >> 3; if (b.x < 50 << 8) b.x = 50 << 8; if (b.x > 910L << 8) b.x = 910L << 8; if (b.y < lo) b.y = lo; if (b.y > hi) b.y = hi; }
	b.px = px8(b.x); b.py = px8(b.y); b.pz = px8(b.z);
	if (mode == PLAY && (b.px < L || b.px > R || b.py < T || b.py > BT)) ball_out();
}
static void take(u8 i) {
	P *p = &pl[i]; u8 k = i % 11 == 0; b.own = i; b.vx = b.vy = b.vz = 0; recv = -1; if (b.last != TM(i)) dbg[9]++;
	if (k && iabs((side[p->team] > 0 ? L : R) - p->px) < 116 && iabs(p->py - CY) < 122) { state(p, HOLDB, 0); if (M.human[p->team]) ctl[p->team] = i; } else if (M.human[p->team] && !k) ctl[p->team] = i;
}
static void contact(u8 i) {	/* can this player reach the ball? */
	P *p = &pl[i]; if (p->st == DOWNED || p->st == OFF || p->st == KICK || b.own == i) return;
	s16 dx = b.px - p->px, dy = b.py - p->py; if (iabs(dx) > 18 || iabs(dy) > 18) return; u8 kp = i % 11 == 0; const Team *t = &teams[M.t[p->team]];
	if (b.own < 0) {
		s16 sp = iabs(b.vx) + iabs(b.vy);
		if (p->st == DIVE || (kp && p->st == OK)) {
			s16 gx = side[p->team] > 0 ? L : R; if (iabs(gx - p->px) < 116 && iabs(dx) < 12 && iabs(dy) < (p->st == DIVE ? 17 : 11) && b.pz < 30) {
				if (sp > 1000) { dbg[10]++; cheer(50); }
				if (sp < 900 || rn(10) < 1 + t->guard) { sfx(S_SAVE); if (p->st == DIVE) { b.vx = b.vy = 0; b.own = i; state(p, HOLDB, 0); if (M.human[p->team]) ctl[p->team] = i; } else take(i); }
				else { sfx(S_SAVE); if (rn(5) < 3) { b.vx = b.vx > 0 ? 440 : -440; b.vy = 1200 + rn(400); if (dy < 0 || (!dy && b.py < CY)) b.vy = -b.vy; b.vz = 150; dbg[15]++; /* tipped wide */ } else { b.vx = -(b.vx >> 1); b.vy = (s16)rn(1200) - 600; b.vz = 200 + rn(200); } b.last = p->team; b.lastp = i; p->cool = 20; }
			} return;
		}
		if (p->st == SLIDE) { if (dist(dx, dy) < 13 && b.pz < 10) { b.vx = (b.vx >> 1) + p->vx; b.vy = (b.vy >> 1) + p->vy; b.last = p->team; b.lastp = i; p->cool = 12; sfx(S_PASS); } return; }
		if (dist(dx, dy) > 10) return;
		if (b.pz > 14) { if (b.pz < 32 && p->st == OK && b.vz < 260) {	/* header */
			s16 gx = side[p->team] > 0 ? R : L; state(p, HEADER, 16); sfx(S_PASS); if (iabs(gx - p->px) < 130 && iabs(p->py - CY) < 100) { b.vz = -40; kick_to(i, gx, CY + (s16)rn(90) - 45, 1150, 20); M.shots[p->team]++; cheer(24); } else { s16 z = b.pz; kick_to(i, p->px + side[p->team] * 90, p->py + (s16)rn(100) - 50, 700, 120); b.z = (s32)z << 8; } state(p, HEADER, 16); } return; }
		if (sp > 1100 && rn(12) > 4 + t->skill) { b.vx = -(b.vx >> 2) + (s16)rn(300) - 150; b.vy = (b.vy >> 2) + (s16)rn(300) - 150; b.last = p->team; b.lastp = i; p->cool = 10; return; }
		take(i); return;
	}
	if (TM(b.own) == p->team) return; P *o = &pl[b.own]; if (o->st == HOLDB) return;
	if (p->st == SLIDE) {
		if (dist(dx, dy) < 13) { u8 v = b.own; b.own = -1; b.vx = p->vx + (s16)rn(300) - 150; b.vy = p->vy + (s16)rn(300) - 150; b.vz = 90; b.last = p->team; b.lastp = i; p->cool = 16; o->cool = 24; sfx(S_TACKLE); recv = -1; if (rn(8) == 0) foul(i, v); else if (rnd() & 1) state(o, DOWNED, 34); }
		else if (dist(o->px - p->px, o->py - p->py) < 10) foul(i, b.own);
		return;
	}
	if (dist(dx, dy) < 9 && p->st == OK && rn(M.human[TM(b.own)] && !M.human[p->team] ? 420 - M.level * 130 : 100) < 5 + t->guard * 2 - teams[M.t[TM(b.own)]].skill) { o->cool = 26; sfx(S_TACKLE); take(i); }
}
static void keeper(u8 i) {
	if (pl[i].st == OK && froze[TM(i)]) { froze[TM(i)]--; pl[i].vx = pl[i].vy = 0; return; }
	P *p = &pl[i]; u8 t = p->team; s16 gx = side[t] > 0 ? L : R, s = side[t], sk = teams[M.t[t]].guard;
	if (p->st == HOLDB) {
		p->vx = p->vy = 0; p->dir = s > 0 ? 2 : 6; if (++p->t > 50 + (i & 7) && !M.human[t]) goto clear; if (M.human[t]) { if (p->t > 200) goto clear; u8 d = D8[pad[t] & 15]; if (p->t > 14 && hit[t] & A_) { p->st = OK; pass(i, d == 8 ? p->dir : d); } else if (p->t > 14 && hit[t] & (B_ | C_)) goto clear; } return;
clear:	p->st = OK; if (rn(3)) { kick_to(i, p->px + s * (230 + rn(120)), CY + (s16)rn(240) - 120, 1150, 760); sfx(S_KICK); } else pass(i, 8); return;
	}
	s16 dx = (b.px - gx) * s, tx = gx + s * 12, ty = CY; s32 toward = -(s32)b.vx * s;
	if (b.own < 0 && toward > 500 && dx < 330 && dx > 4) {	/* a shot is coming: where will it cross? */
		s16 n = divs((s32)(iabs(b.px - p->px)) << 8, toward), y = b.py + (s16)((s32)b.vy * n >> 8), dy = y - p->py;
		if (iabs(y - CY) < MOUTH + 12) {
			if (iabs(dy) > 9 && n < 17 && n > 1 && iabs(dy) < 62) { s16 v = divs((s32)dy << 8, n), m = 480 + sk * 50; if (v > m) v = m; if (v < -m) v = -m; p->vy = v; p->vx = 0; p->dir = s > 0 ? 2 : 6; p->an = dy < 0 ? F_DIVEL : F_DIVER; state(p, DIVE, 34); return; }
			ty = y; go(p, i, tx, ty, 300 + sk * 24); return;
		}
	}
	ty = CY + ((b.py - CY) >> 2); if (ty < CY - 30) ty = CY - 30; if (ty > CY + 30) ty = CY + 30;
	if (dx < 120 && iabs(b.py - CY) < 90) {
		if (b.own < 0 && b.pz < 30 && nearest_opp(t, b.px, b.py) > dist(b.px - p->px, b.py - p->py)) { go(p, i, b.px, b.py, 380); return; }
		if (b.own >= 0 && TM(b.own) != t && dx < 70) { go(p, i, b.px, b.py, 330); return; } tx = gx + s * 24;
	}
	go(p, i, tx, ty, 300); if (!(p->vx | p->vy)) p->dir = s > 0 ? 2 : 6;
}
static void home(P *p, u8 i) {	/* where the shape wants this player */
	u8 t = p->team, n = i - t * 11; s8 s = side[t]; s16 x = FX[n] * 6 + (FX[n] >> 2), y = T + (FY[n] * 21 >> 3), bd = s > 0 ? b.px - L : R - b.px; u8 mine = b.own >= 0 ? TM(b.own) == t : b.last == t;
	x += (bd - 408) * 9 >> 4; x += mine ? 46 : -34; y += (b.py - CY) >> 2; if (n > 8 && !mine) x += 40; if (n < 5 && x > 480) x = 480; if (x < 60) x = 60; if (x > 770) x = 770;
	if (mode != PLAY && kickk == KO && x > 390) x = 390;
	y += (s8)((anyf + i * 37) & 63) > 31 ? 6 : -6; if (y < T + 10) y = T + 10; if (y > BT - 10) y = BT - 10; p->tx = s > 0 ? L + x : R - x; p->ty = y;
}
static void think(P *p, u8 i) {	/* computer player on the ball */
	u8 t = p->team; s8 s = side[t]; s16 gx = s > 0 ? R : L, dx = (gx - p->px) * s, dy = iabs(p->py - CY), o = nearest_opp(t, p->px + s * 14, p->py); u8 r = rn(100);
	if (dx < 210 && dy < 120 && r < (dx < 120 ? 45 : 14)) { shoot(i, 6 + rn(18), 8, 1); return; }
	if (dx < 90 && dy > 100 && r < 40) { kick_to(i, gx - s * 60, CY + (s16)rn(70) - 35, 1150, 430); recv = t * 11 + 9 + (rnd() & 1); sfx(S_KICK); return; }
	if ((o < 30 && r < 42) || r < 7) { pass(i, 8); return; }
	s16 tx = gx - s * 40, ty = dx < 260 ? CY + ((p->py - CY) >> 1) : p->py; if (o < 44) ty += p->py > CY ? (rnd() & 1 ? -70 : 50) : (rnd() & 1 ? 70 : -50); p->tx = tx; p->ty = ty < T + 14 ? T + 14 : ty > BT - 14 ? BT - 14 : ty;
}
static void human(P *p, u8 i, u8 t) {
	u8 d = D8[pad[t] & 15], h = hit[t]; s16 sp = speed(p, i);
	if (b.own == i) {
		if (d < 8) steer(p, d, sp); else p->vx = p->vy = 0;
		if (h & A_) { charge[t] = 0; pass(i, d == 8 ? p->dir : d); return; }
		if (pad[t] & (B_ | C_)) { if (charge[t] < 32) charge[t]++; if (charge[t] == 32) goto go_; }
		else if (charge[t]) { go_: { u8 c = charge[t]; charge[t] = 0; shoot(i, c, d, 0); } }
		return;
	}
	charge[t] = 0;
	if (d < 8) steer(p, d, sp); else if (recv == i || (b.own < 0 && near_[t] == i)) go(p, i, b.px + (b.vx >> 5), b.py + (b.vy >> 5), sp); else p->vx = p->vy = 0;
	if (h & (B_ | C_) && b.pz < 20 && (b.own < 0 || TM(b.own) != t)) { p->vx = (s32)UX[p->dir] * 700 >> 8; p->vy = (s32)UY[p->dir] * 620 >> 8; state(p, SLIDE, 30); sfx(S_PASS); return; }
	if (h & A_ && near_[t] != i) ctl[t] = near_[t]; else if (h & A_) ctl[t] = second[t];
}
static void rank(u8 t) {	/* who is closest to the ball? */
	s16 m = 9999, n = 9999; u8 a = t * 11 + 1, c = a + 1; s16 x = b.px + (b.vx >> 5), y = b.py + (b.vy >> 5);
	for (u8 i = t * 11 + 1; i < t * 11 + 11; i++) { P *p = &pl[i]; if (p->st == OFF || p->st == DOWNED) continue; s16 d = dist(p->px - x, p->py - y); if (d < m) { n = m; c = a; m = d; a = i; } else if (d < n) { n = d; c = i; } }
	near_[t] = a; second[t] = c; if (!M.human[t]) return;
	if (b.own >= 0 && TM(b.own) == t && (b.own % 11 || pl[b.own].st == HOLDB)) { ctl[t] = b.own; return; } if (recv >= 0 && TM(recv) == t) { ctl[t] = recv; return; }
	P *q = &pl[ctl[t] < 0 ? a : ctl[t]]; if (ctl[t] < 0 || ctl[t] % 11 == 0 || q->st == OFF || dist(q->px - x, q->py - y) > m + 70) ctl[t] = a;
}
static void act(u8 i) {
	P *p = &pl[i]; u8 t = p->team;
	switch (p->st) {
	case OFF: return;
	case SLIDE: p->vx -= p->vx >> 5; p->vy -= p->vy >> 5; if (p->t < 10) p->vx = p->vy = 0; goto tm;
	case DIVE: if (p->t < 16) p->vy = 0; goto tm;
	case KICK: p->vx -= p->vx >> 3; p->vy -= p->vy >> 3; goto tm;
	case HEADER: goto tm;
	case CHEER: if (p->t > 150) break; { P *q = &pl[b.lastp]; if (p != q && i % 11) go(p, i, q->px + ((i & 3) * 16) - 24, q->py + (i & 4 ? 12 : -12), 260); else p->vx = p->vy = 0; } goto tm;
	case DOWNED: case THROWIN: p->vx = p->vy = 0; if (p->st == THROWIN && mode != PLAY) return;
tm:		if (p->t) p->t--; if (!p->t) { p->st = OK; p->vx = p->vy = 0; } return;
	}
	if (mode == PLAY) {
		if (i == t * 11) { if (b.own == i && p->st != HOLDB) { if (M.human[t] && ctl[t] == i) human(p, i, t); else if ((anyf & 7) == 0) pass(i, 8); return; } keeper(i); return; }
		if (M.human[t] && ctl[t] == i) { human(p, i, t); return; }
		if (b.own == i) { if (!((anyf + i) & 7)) { think(p, i); if (b.own != i) return; } go(p, i, p->tx, p->ty, speed(p, i)); return; }
		if (recv == i) { go(p, i, b.px + (b.vx >> 4), b.py + (b.vy >> 4), speed(p, i)); return; }
		u8 we = b.own >= 0 && TM(b.own) == t;
		if (!we && near_[t] == i && !(recv >= 0 && TM(recv) == t)) {
			go(p, i, b.px + (b.vx >> 5), b.py + (b.vy >> 5), speed(p, i));
			if (b.own >= 0 && !M.human[t]) { s16 d = dist(b.px - p->px, b.py - p->py); if (d < 26 && d > 12 && !rn(140 - M.level * 30)) { p->vx = (s32)UX[p->dir] * 700 >> 8; p->vy = (s32)UY[p->dir] * 620 >> 8; state(p, SLIDE, 30); } } return;
		}
		if (!we && b.own >= 0 && second[t] == i) { s16 gx = side[t] > 0 ? L : R; go(p, i, b.px + ((gx - b.px) >> 3), b.py + ((CY - b.py) >> 3), speed(p, i)); return; }
		if (!((anyf + i) & 15)) home(p, i); go(p, i, p->tx, p->ty, dist(p->tx - p->px, p->ty - p->py) > 40 ? speed(p, i) - 30 : 200);
	} else if (mode == STOP || mode == WALK || mode == READY_) {
		if (i == taker && mode != STOP) return;
		if (!((anyf + i) & 7) || mode == STOP) {
			home(p, i); if (i % 11 == 0) { p->tx = side[t] > 0 ? L + 12 : R - 12; p->ty = CY; }
			if (kickk == PEN && i % 11) { s16 gx = side[rteam] > 0 ? R : L; p->tx = gx - side[rteam] * (130 + (i * 13 & 63)); }
			else if (t != rteam && kickk != KO && i % 11) { s16 dx = p->tx - rx, dy = p->ty - ry; if (dist(dx, dy) < 56) { p->tx = rx + (rx > CX ? -60 : 60); p->ty = ry + (dy > 0 ? 26 : -26); } }
			if (kickk == CORNER && i - t * 11 > 5) { s16 gx = rx < CX ? L : R, sg = rx < CX ? 1 : -1; p->tx = gx + sg * (34 + (i * 29 & 63)); p->ty = CY + ((i * 41) & 127) - 64; }
		}
		go(p, i, p->tx, p->ty, 420); if (!(p->vx | p->vy)) p->dir = head(b.px - p->px, b.py - p->py);
	} else p->vx = p->vy = 0;
}
static void deadball(void) {
	P *p; u8 t = rteam;
	if (dead) dead--;
	switch (mode) {
	case GOAL: if (!dead) { unmessage(); if (golden) { over = 1; return; } for (u8 i = 0; i < 22; i++) if (pl[i].st == CHEER) state(&pl[i], OK, 0); restart(KO, rteam, CX, CY); dead = 2; } return;
	case ENDHALF: if (!dead) over = 2; return;
	case STOP: if (dead) return; {
			s16 m = 9999; taker = 255; if (kickk == GKICK) taker = t * 11; else { u8 k0 = kickk == KO ? 9 : 1; for (u8 i = t * 11 + k0; i < t * 11 + 11; i++) if (pl[i].st != OFF) { s16 d = dist(pl[i].px - rx, pl[i].py - ry); if (kickk == PEN || kickk == CORNER) d -= (i - t * 11) * 12; if (d < m) { m = d; taker = i; } } if (taker == 255) taker = t * 11 + 5; }
			b.x = (s32)rx << 8; b.y = (s32)ry << 8; b.z = 0; b.vx = b.vy = b.vz = 0; b.own = -1; pl[taker].st = OK; mode = WALK; dead = 200; for (u8 i = 0; i < 22; i++) if (pl[i].st == DIVE || pl[i].st == HOLDB || pl[i].st == SLIDE) pl[i].st = OK;
		} return;
	case WALK: {
			p = &pl[taker]; s8 s = side[t]; s16 ax = rx - (kickk == THROW ? 0 : kickk == CORNER ? (rx < CX ? 9 : -9) : s * 9), ay = ry + (kickk == CORNER ? (ry < CY ? -5 : 5) : 0); state(p, OK, 0); go(p, taker, ax, ay, 460); if (M.human[t]) ctl[t] = taker;
			if (dist(ax - p->px, ay - p->py) < 5 || dead < 2) {
				u8 far = 0; if (dead > 90) for (u8 i = 0; i < 22; i++) if (i != taker && pl[i].st == OK && dist(pl[i].tx - pl[i].px, pl[i].ty - pl[i].py) > 40) far++;
				if (far > (kickk == KO ? 1 : 8)) { p->vx = p->vy = 0; return; }
				p->x = (s32)ax << 8; p->y = (s32)ay << 8; p->vx = p->vy = 0; mode = READY_; dead = M.human[t] ? 250 : 30 + rn(30); p->dir = kickk == THROW ? (ry < CY ? 4 : 0) : kickk == CORNER ? (ry < CY ? 4 : 0) : s > 0 ? 2 : 6; if (kickk == THROW) { state(p, THROWIN, 14); b.z = 26 << 8; } if (kickk == KO) sfx(S_WHISTLE); }
		} return;
	case READY_: {
			p = &pl[taker]; u8 d = M.human[t] ? D8[pad[t] & 15] : 8, h = hit[t] & (A_ | B_ | C_); u8 cpu = !M.human[t]; if (d < 8) p->dir = d;
			if (!cpu && kickk != THROW && !(hit[t] & A_)) { if (pad[t] & (B_ | C_)) { if (charge[t] < 32) charge[t]++; h = 0; } else if (charge[t]) h = B_; if (dead > 2 && h != B_) h = 0; }
			if (cpu ? dead : (!h && dead)) return; mode = PLAY; if (mt > 0) mt = 1; u8 i = taker, c = charge[t]; charge[t] = 0; if (!cpu && !h) h = A_;
			if (kickk == PEN) {	/* the keeper has to guess: one way, the other, or stand still */
				froze[!t] = 16; shoot(i, cpu ? 4 + rn(12) : c, d, cpu); P *k = &pl[t ? 0 : 11]; u8 g = rn(3);
				if (g && k->st != OFF) { k->vx = 0; k->vy = g == 1 ? -330 : 330; k->dir = side[!t] > 0 ? 2 : 6; k->an = g == 1 ? F_DIVEL : F_DIVER; state(k, DIVE, 34); } return;
			}
			if (kickk == THROW) { pass(i, cpu ? 8 : p->dir); if (b.vz < 100) b.vz = 160; b.z = 24 << 8; if (iabs(b.vx) > 760) b.vx -= b.vx >> 2; if (iabs(b.vy) > 760) b.vy -= b.vy >> 2; b.y = (s32)(ry < CY ? T + 2 : BT - 2) << 8; b.py = px8(b.y); return; }
			if (kickk == KO) { u8 k = t * 11 + 6 + (rnd() & 1); if (cpu || h & A_) { if (pl[k].st == OFF) k = t * 11 + 5; kick_to(i, pl[k].px, pl[k].py, 700, 0); recv = k; sfx(S_PASS); return; } }
			if (kickk == CORNER && (cpu || !(h & A_))) { s16 gx = rx < CX ? L + 52 : R - 52; kick_to(i, gx, CY + (s16)rn(80) - 40, 1000, 560); recv = t * 11 + 9 + (rnd() & 1); if (pl[recv].st == OFF) recv = -1; sfx(S_KICK); cheer(24); return; }
			if (kickk == GKICK && (cpu || !(h & A_))) { kick_to(i, p->px + side[t] * 300, CY + (s16)rn(260) - 130, 1200, 760); sfx(S_KICK); return; }
			if (cpu) { s16 gx = side[t] > 0 ? R : L; if (iabs(gx - p->px) < 220 && rn(3)) shoot(i, 14 + rn(10), 8, 1); else pass(i, 8); } else if (h & A_) pass(i, d == 8 ? p->dir : d); else shoot(i, c, d, 0);
		}
	}
}
static void move(P *p) {
	if (p->st == OFF) return; p->x += p->vx; p->y += p->vy; if (p->x < 40L << 8) p->x = 40L << 8; if (p->x > 920L << 8) p->x = 920L << 8; if (p->y < 100L << 8) p->y = 100L << 8; if (p->y > 470L << 8) p->y = 470L << 8; p->px = px8(p->x); p->py = px8(p->y);
}
static void apart(void) {	/* team-mates and rivals do not stand inside each other: a few pairs a frame */
	static u8 k; for (u8 n = 0; n < 10; n++) { if (++k >= 22 * 11) k = 0; u8 i = k % 22, j = i + 1 + k / 22; if (j > 21) j -= 22; P *p = &pl[i], *q = &pl[j]; if (p->st || q->st) continue; s16 dx = p->px - q->px, dy = p->py - q->py; if (iabs(dx) < 9 && iabs(dy) < 7) { s16 f = dx > 0 || (!dx && i > j) ? 400 : -400; if (b.own != i) p->x += f; if (b.own != j) q->x -= f; } }
}
/* ---- drawing ---- */
static u8 radar[1920] __attribute__((aligned(4))); static u16 rback[960];
static void dot(s16 x, s16 y, u8 c) {
	u8 rx_ = (x - 40) * 7 >> 6, ry_ = (y - 88) * 3 >> 5; if (rx_ > 93 || ry_ > 37) return; rx_++; ry_++;
	for (u8 n = 0; n < 2; n++) { u8 yy = ry_ + n; u16 row = (yy >> 3) * 384 + (yy & 7) * 4; for (u8 m = 0; m < 2; m++) { u8 xx = rx_ + m; u8 *a = &radar[row + ((xx & 0xf8) << 2) + (xx >> 1 & 3)]; *a = xx & 1 ? (*a & 0xf0) | c : (*a & 15) | c << 4; } }
}
static void radar_init(void) {
	u8 *a = (u8 *)rback; for (u8 y = 0; y < 40; y++) for (u8 x = 0; x < 96; x++) { u8 e = !y || y == 39 || !x || x == 95 || x == 47, v = e ? 10 : (x ^ y) & 1 ? 1 : 0; u16 o = (y >> 3) * 384 + (y & 7) * 4 + ((x & 0xf8) << 2) + (x >> 1 & 3); a[o] = x & 1 ? (a[o] & 0xf0) | v : (a[o] & 15) | v << 4; }
	for (u8 r = 0; r < 5; r++) for (u8 c = 0; c < 12; c++) box(14 + c, 22 + r, 1, 1, ATTR(3, 1) | (V_RADAR + r * 12 + c));
}
static void radar_step(void) {
	static u8 k; if (++k > 12) k = 0; if (!k) { u32 *d = (u32 *)radar; const u32 *s = (u32 *)rback; for (u8 n = 60; n--;) { *d++ = *s++; *d++ = *s++; *d++ = *s++; *d++ = *s++; *d++ = *s++; *d++ = *s++; *d++ = *s++; *d++ = *s++; } }
	else if (k < 8) { u8 e = k * 3; for (u8 i = e - 3; i < e; i++) if (pl[i].st != OFF) dot(pl[i].px, pl[i].py, i > 10 ? 6 : 13); if (k == 7) { if (pl[21].st != OFF) dot(pl[21].px, pl[21].py, 6); dot(b.px, b.py, 12); } }	/* three dots a frame */
	else dma(radar + (k - 8) * 384, (V_RADAR + (k - 8) * 12) << 5, 192, 2);
}
static void column(s16 c) { dma(&ground_m[c * 64], PLANE_B + ((c & 63) << 1), 64, 128); }
static void camera(u8 snap) {
	s16 x = b.px - 160 + (b.vx >> 5), y = b.py - 118; if (x < 0) x = 0; if (x > 640) x = 640; if (y < 0) y = 0; if (y > 288) y = 288;
	if (snap) { camx = x; camy = y; } else { s16 dx = (x - camx) >> 3, dy = (y - camy) >> 3; if (dx > 7) dx = 7; if (dx < -7) dx = -7; if (dy > 7) dy = 7; if (dy < -7) dy = -7; camx += dx; camy += dy; }
	s16 c = camx >> 3; if (snap) { for (s16 i = 0; i < 41 && c + i < 120; i++) { column(c + i); if ((i & 15) == 15) frame(); } frame(); mapcol = c; }
	while (mapcol < c) { mapcol++; if (mapcol + 40 < 120) column(mapcol + 40); } while (mapcol > c) { mapcol--; column(mapcol); }
	scroll_x = camx; scroll_y = camy;
}
static u8 pose(P *p) {
	switch (p->st) {
	case KICK: return p->t > 9 ? F_KICK : F_KICK + 1; case SLIDE: return F_SLIDE; case DOWNED: return F_DOWN; case HEADER: return F_HEAD; case DIVE: return p->t > 22 ? p->an : p->an + 1; case HOLDB: return F_HOLD;
	case THROWIN: return mode == PLAY ? F_THROW + 1 : F_THROW; case CHEER: if (!(p->vx | p->vy)) return F_CHEER + (p->t >> 3 & 1);
	}
	if (!(p->vx | p->vy)) return p == &pl[0] || p == &pl[11] ? F_READY : F_STAND;
	p->an += (iabs(p->vx) + iabs(p->vy)) >> 5; if (p->an >= 192) p->an -= 192; return F_RUN + (p->an >> 5);
}
static void draw(void) {
	u8 up = 0; static u8 rr;
	{ static s16 ky[24]; u8 *o = ord; s16 *k = ky + 1; ky[0] = 0x7fff;	/* nearly in order already, so an insertion sort is quick */
	for (u8 i = 0; i < 23; i++, o++, k++) { u8 v = *o; s16 y = v == 22 ? b.py : pl[v].py; s16 *q = k; u8 *r = o; while (q[-1] < y) { *q = q[-1]; q--; *r = r[-1]; r--; } *q = y; *r = v; } }
	for (u8 t = 0; t < 2; t++) if (M.human[t] && ctl[t] >= 0) { P *p = &pl[ctl[t]]; sprite(p->px - camx - 3, p->py - camy - 35, 0, ATTR(3, 0) | (t ? T_MARK2 : T_MARK1)); if (charge[t]) for (u8 k = 0; k < charge[t] >> 2; k++) sprite(p->px - camx - 16 + k * 4, p->py - camy - 42, 0, ATTR(3, 0) | T_BAR); }
	for (u8 k = 0; k < 23; k++) {
		u8 i = ord[k]; if (i == 22) { sprite(b.px - camx - 3, b.py - b.pz - camy - 6, 0, ATTR(3, 0) | (T_BALL + ((b.px + b.py) >> 2 & 3))); continue; }
		P *p = &pl[i]; if (p->st == OFF) continue; s16 x = p->px - camx - 12, y = p->py - camy - 27; if (x < -30 || x > 326 || y < -34 || y > 230) continue;
		u8 d = p->dir, fl = d > 4; if (fl) d = 8 - d; p->want = (p->look * NFRAMES + pose(p)) * 5 + d;
		sprite(x, y, 11, ATTR(i % 11 ? 1 + p->team : 3, 0) | fl << 11 | (V_PLAYER + i * 12));
	}
	sprite(b.px - camx - 2, b.py - camy - 3, 0, ATTR(3, 0) | T_SHADOW);
	for (u8 n = 0; n < 22; n++) { if (++rr > 21) rr = 0; P *p = &pl[rr]; if (p->want == p->have || p->st == OFF) continue; if (up == 11 || dma_words > 2700) { rr--; break; } p->have = p->want; dma(players_t + (u32)p->want * 384, (V_PLAYER + rr * 12) << 5, 192, 2); up++; }
}
static void setup(void) {
	for (u8 i = 0; i < 22; i++) { P *p = &pl[i]; u8 st = p->st == OFF, c = p->card; if (!half && !golden) { *p = (P){ 0 }; st = c = 0; } p->team = i > 10; p->base = base_speed(p, i); p->look = (u8)((i * 5 + M.t[p->team] * 3) % 7) % 3; if (i % 11) p->look += teams[M.t[p->team]].pat * 3; p->st = st ? OFF : OK; p->card = c; p->t = p->cool = 0; p->have = 0xffff; ord[i] = i; }
	ord[22] = 22; b.own = -1; b.x = (s32)CX << 8; b.y = (s32)CY << 8; b.z = b.vx = b.vy = b.vz = 0; b.px = CX; b.py = CY; b.last = 0; recv = -1; ctl[0] = ctl[1] = -1; mode = STOP; kickk = KO;
	for (u8 i = 0; i < 22; i++) { P *p = &pl[i]; home(p, i); if (i % 11 == 0) { p->tx = side[p->team] > 0 ? L + 12 : R - 12; p->ty = CY; } p->x = (s32)p->tx << 8; p->y = (s32)p->ty << 8; p->px = p->tx; p->py = p->ty; p->vx = p->vy = 0; p->dir = side[p->team] > 0 ? 2 : 6; }
	rank(0); rank(1); clk = 0;
}
static void line(u8 y, const char *s, u8 hi) { u8 n = 0; while (s[n]) n++; text(20 - (n >> 1), y, s, ATTR(3, 1) + (hi ? 64 : 0)); }
static void stats(const char *title) {
	box(3, 1, 34, 25, ATTR(3, 1) | T_DARK); line(2, title, 1); char *p = buf; const char *s = teams[M.t[0]].name; while (*s) *p++ = *s++; *p++ = ' '; p = num(p, M.score[0]); *p++ = '-'; p = num(p, M.score[1]); *p++ = ' '; s = teams[M.t[1]].name; while (*s) *p++ = *s++; *p = 0; line(4, buf, 0); u8 gn[2] = { 0, 0 };
	for (u8 i = 0; i < M.scorers; i++) { if (gn[M.goal[i].team] > 5) continue; p = buf; u8 w = M.goal[i].who; p = num(p, M.goal[i].min); *p++ = '\''; *p++ = ' '; s = pname(M.t[TM(w)], w % 11); while (*s) *p++ = *s++; if (TM(w) != M.goal[i].team) { s = " (OG)"; while (*s) *p++ = *s++; } *p = 0; text(M.goal[i].team ? 21 : 4, 7 + 2 * gn[M.goal[i].team]++, buf, ATTR(3, 1)); }
	p = buf; p = num(p, M.shots[0]); s = "  SHOTS  "; while (*s) *p++ = *s++; p = num(p, M.shots[1]); *p = 0; line(20, buf, 0); p = buf; p = num(p, M.fouls[0]); s = "  FOULS  "; while (*s) *p++ = *s++; p = num(p, M.fouls[1]); *p = 0; line(22, buf, 0); line(24, "PRESS START", 1);
	for (u16 n = 0; n < 1200; n++) { frame(); if ((hit[0] | hit[1]) & (START | A_ | B_ | C_)) break; if (!(M.human[0] | M.human[1]) && n > 240) break; } sfx(S_OK);
}
static u8 pause(void) {	/* 1 = leave the match */
	u8 sel = 0; box(12, 9, 16, 7, ATTR(3, 1) | T_DARK); line(10, "PAUSED", 1); crowd(0);
	for (;;) { text(15, 12, sel ? "  RESUME  " : "> RESUME  ", ATTR(3, 1)); text(15, 14, sel ? "> LEAVE   " : "  LEAVE   ", ATTR(3, 1)); draw(); frame(); u8 h = hit[0] | hit[1]; if (h & (UP | DOWN)) { sel ^= 1; sfx(S_MOVE); } if (h & (START | A_ | B_ | C_)) break; }
	box(12, 9, 16, 7, 0); crowd(2); return sel;
}
static const u8 INC[3] = { 96, 64, 38 };
void match(void) {
	u8 quit = 0; half = golden = over = 0; M.score[0] = M.score[1] = M.scorers = 0; M.shots[0] = M.shots[1] = M.fouls[0] = M.fouls[1] = M.cards[0] = M.cards[1] = 0; side[0] = 1; side[1] = -1; mt = 0; dbg[0]++; dbg[2] = dbg[3] = 0;
	music(0); screen(0); clear_a(); nspr = 0; frame(); load(BASE_BG, ground_t, GROUND_TILES); load(0, rback, 0);
	for (u8 i = 0; i < 16; i++) pal_to[i] = pal_ground[i];
	kit(pal_to + 16, M.t[0], 0); { u8 a = teams[M.t[0]].shirt, c = teams[M.t[1]].shirt; kit(pal_to + 32, M.t[1], a == c); }
	{ static const Team k = { "", "", 0, 6, 6, 1, 6, 1, 0, 0, 0 }; extern void kitraw(u16 *, const Team *, u8); kitraw(pal_to + 48, &k, 0); }
	radar_init(); u8 first = rnd() & 1;
	for (;;) {
		setup(); rteam = golden ? rnd() & 1 : half ? !first : first; restart(KO, rteam, CX, CY); dead = 60; camera(1); for (u8 i = 0; i < 4; i++) { draw(); frame(); } hud(); clock_(); crowd(2); screen(1); fade(1); over = 0; dbg[13] = M.shots[0]; message(golden ? "NEXT GOAL WINS" : half ? "SECOND HALF" : "KICK OFF");
		while (!over) {
			anyf++; if ((hit[0] & START && M.human[0]) || (hit[1] & START && M.human[1]) || (hit[0] & START && !(M.human[0] | M.human[1]))) { if (pause()) { quit = 1; break; } }
			if (anyf & 1) rank(anyf >> 1 & 1);
			if (mode != PLAY) deadball();
			for (u8 i = 0; i < 22; i++) if (!((anyf + i) & 1) || pl[i].st != OK || i == b.own || i == (u8)ctl[0] || i == (u8)ctl[1]) act(i);	/* the rest rethink every other frame */
			for (P *p = pl; p < pl + 22; p++) move(p);
			ball_move(); if (mode == PLAY) { s16 x = b.px, y = b.py; u8 k = anyf & 1 ? 0 : 11; for (u8 n = 0; n < 22; n++) { P *p = &pl[k]; if (p->cool) p->cool--; else { s16 d = p->px - x; if (d < 19 && d > -19) { d = p->py - y; if (d < 19 && d > -19) { contact(k); if (mode != PLAY) break; x = b.px; y = b.py; } } } if (++k == 22) k = 0; } }
			apart(); if (mode == PLAY && recv >= 0 && !b.vx && !b.vy && b.own < 0) recv = -1;
			for (u8 t = 0; t < 2; t++) if (mode == PLAY && M.human[t] && b.own < 0 && b.last == t && iabs(b.vx) + iabs(b.vy) > 900 && pad[t] & (UP | DOWN)) b.vy += pad[t] & UP ? -10 : 10;	/* bend it */
			if (mode == PLAY) { clk += INC[M.len]; if (!(anyf & 31)) clock_(); if (!golden && clk > 45UL * 60 * 256) { mode = ENDHALF; dead = 90; sfx(S_WHISTLE3); unmessage(); message(half ? "FULL TIME" : "HALF TIME"); b.own = -1; } }
			if (mt && !--mt) unmessage();
			camera(0); draw(); radar_step(); dbg[4] = mode; dbg[13] = M.shots[0]; dbg[14] = M.shots[1]; dbg[5] = kickk; dbg[11] = b.px; dbg[12] = b.py; frame();
		}
		unmessage(); if (quit) { M.score[0] = 0; M.score[1] = 3; M.decided = 0; break; }
		crowd(1); M.decided = 1; if (!half) { stats("HALF TIME"); half = 1; side[0] = -1; side[1] = 1; } else if (M.cup && M.score[0] == M.score[1]) { stats("LEVEL AFTER NINETY"); golden = 1; } else { stats("FULL TIME"); break; }
		fade(0); screen(0); clear_a(); radar_init();
	}
	crowd(0); fade(0); screen(0); clear_a();
}
