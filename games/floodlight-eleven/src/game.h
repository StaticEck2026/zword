#pragma once
#include "md.h"
typedef struct { const char *name, *abbr; u8 pat, shirt, trim, shorts, socks, alt; u8 pace, skill, guard; } Team;
#define NTEAMS 16
extern const Team teams[NTEAMS]; extern const u16 colours[10];
typedef struct { u8 t[2]; u8 human[2]; u8 len, level, cup, seed; u8 score[2]; u8 scorers; struct { u8 team, who, min; } goal[12]; u8 shots[2], fouls[2], cards[2]; u8 decided; } Match;
extern Match M; void match(void); void kit(u16 *p, u8 team, u8 alt); const char *pname(u8 team, u8 n);
void title_screen(void); extern u16 dbg[16];
