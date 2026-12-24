#ifndef FANN
#define FANN 8				/* cells of moving spectators painted per picture at most (also in match.c) */
#endif
| NHL '94 for the Amiga 1200: start-up, interrupts and the calls the game logic makes into the native engine
	.equ	CACHE0,0x184600
#define bqget 0x120.w
#define bqend 0x124.w
#define bqidle 0x128.w
#define hold 0x12a.w
#define bq 0x12c.w
#define rget 0x130.w
#define rend 0x134.w
#define clget 0x138.w
#define clend 0x13c.w
	.macro	PUBLISH				| tell the interrupt about the new entry; wake it if it has run dry
	move.l	%a1,bqend
	tst.w	bqidle
	jeq	9f
	clr.w	bqidle
	move.l	#0x80408040,0xdff09a		| allow it and ask for it
9:
	.endm	.text
	.globl	_start
_start:	move.w	#0x2700,%sr			| d0: 2 MB of fast memory or 0, d1: how to set the caches
	move.l	%d1,%d7
	tst.l	%d0
	jeq	8f
	move.l	%d0,%a2				| everything the processor works with goes there: a copy at the same distances
	sub.l	%a0,%a0
	move.l	%a2,%a1
	move.l	#0x40000-1,%d1
1:	move.l	(%a0)+,(%a1)+
	subq.l	#1,%d1
	jpl	1b
	lea	0x100000+SNDLEN,%a3		| list: places in the copy, places in chip memory, entry points in chip memory
	move.l	%a2,%a0
	jbsr	5f
	sub.l	%a0,%a0
	jbsr	5f
	move.l	(%a3)+,%d1
	jra	3f
2:	move.l	(%a3)+,%a0			| a routine called through a pointer: on to its copy
	move.w	#0x4ef9,(%a0)+
	lea	-2(%a0,%d0.l),%a1
	move.l	%a1,(%a0)
3:	subq.l	#1,%d1
	jpl	2b
	movec	%d7,%cacr
	lea	8f,%a1				| no difference yet: this is still the first copy
	add.l	%d0,%a1
	jmp	(%a1)
5:	move.l	(%a3)+,%d1
	jra	7f
6:	move.l	(%a3)+,%a1
	add.l	%d0,(%a0,%a1.l)
7:	subq.l	#1,%d1
	jpl	6b
	rts
8:	lea	bss_start,%a0
	lea	bss_end,%a1
1:	clr.l	(%a0)+
	cmp.l	%a1,%a0
	jcs	1b
	lea	host_stack_end,%sp
	lea	vectors,%a0
	movec	%a0,%vbr
	move.l	%d7,cacrv
	jbsr	host_main
	jbsr	h_stack
	jmp	rom0+0x76b8			| the game's own entry
	.globl	h_stack
h_stack: move.l	(%sp),stkret			| the game empties its stack: 0x7600, or above everything in fast memory
	lea	0x7600,%sp
	cmp.l	#rom0,%sp
	jcc	1f
	lea	rom0+0x202000,%sp
1:	move.l	stkret,-(%sp)
	rts
	.globl	set_cacr
set_cacr: move.l 4(%sp),%d0
	movec	%d0,%cacr
	rts
	.globl	irq_none,irq_l2,irq_l3,irq_l4,irq_crash
irq_none: rte
irq_l2:	movem.l	%d0-%d1/%a0-%a1,-(%sp)
	jbsr	level2
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
	rte
irq_l4:	movem.l	%d0-%d7/%a0-%a6,-(%sp)
	jbsr	audio_irq
	movem.l	(%sp)+,%d0-%d7/%a0-%a6
	rte
#ifdef PROFILE
	.globl	irq_l6
irq_l6:	movem.l	%d0-%d1/%a0-%a1,-(%sp)
	move.l	18(%sp),-(%sp)
	jbsr	prof
	addq.l	#4,%sp
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
	rte
#endif
irq_l3:	tst.w	bqidle
	jne	5f
	movem.l	%a0-%a1,-(%sp)
	lea	0xdff040,%a1
	btst	#6,-0x21(%a1)			| a blit has finished: start the next one of the list
	jeq	50f
	move.l	bqget,%a0
1:	btst	#6,-62(%a1)
	jne	1b
	move.w	#0x40,0x5c(%a1)
#ifdef CHKRACE
	movem.l	%d0-%d1/%a0-%a1,-(%sp)
	move.l	%a0,-(%sp)
	jbsr	race_chk
	addq.l	#4,%sp
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
#endif
	cmp.l	bqend,%a0
	jeq	4f
	move.l	(%a0)+,(%a1)+			| control, masks, four addresses
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	jeq	3f
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,8(%a1)			| 0x60, 0x64
2:	move.l	(%a0)+,12(%a1)
	move.l	(%a0)+,4(%a1)			| 0x5c: size, and go
	move.l	%a0,bqget
	movem.l	(%sp)+,%a0-%a1
	rte
3:	addq.l	#4,%a0				| a plain copy: nothing to say about the other two sources
	addq.l	#4,%a1
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	addq.l	#4,%a0
	jra	2b
4:	move.w	#0x40,0x5a(%a1)			| nothing left
	move.w	#1,bqidle
	movem.l	(%sp)+,%a0-%a1
	btst	#0,0x3f78.w			| was the picture waiting for this?
	jne	1f
	rte
1:	btst	#2,0x3f78.w
	jne	6f
	movem.l	%d0-%d7/%a0-%a6,-(%sp)
	jbsr	c_late
	tst.l	%d0
	jeq	2f
	bclr	#0,0x3f78.w
	jsr	rom0+0x15e6e
2:	movem.l	(%sp)+,%d0-%d7/%a0-%a6
6:	rte
50:	movem.l	(%sp)+,%a0-%a1
5:	btst	#5,0xdff01f
	jeq	6f
	btst	#5,0xdff01d			| asked for, but switched off: this is a late "blit finished" inside the frame interrupt itself
	jne	1f
6:	rte
1:
	move.l	2(%sp),lastpc
	movem.l	%d0-%d7/%a0-%a6,-(%sp)
	move.w	#0x20,0xdff09c
	move.w	#0x20,0xdff09c
	move.w	#0x20,0xdff09a			| no second frame interrupt inside this one
	move.w	#0x2200,%sr
	jbsr	vbl_pre			| returns how many 1/60 s steps are due
	tst.l	0x303a.w
	jeq	8f
#ifdef DET
	tst.w	deton				| test: the game's clock goes two steps for every picture, whatever the time
	jeq	1f
	btst	#2,0x3f78.w
	jne	8f
	bclr	#0,0x3f78.w
	jeq	2f
	jsr	rom0+0x15e6e
2:	jsr	h_fade
	jra	8f
1:
#endif
	move.l	%d0,%d2
	jeq	8f
7:	clr.w	-(%sp)			| call the game's own frame handler as if it were the interrupt
	pea	6f(%pc)
	move.w	%sr,-(%sp)
	move.l	%d2,vsteps
	move.l	0x303a.w,%a0
	jmp	(%a0)
6:	subq.l	#1,vsteps
	move.l	vsteps,%d2
	jne	7b
8:	jbsr	vbl_post
	tst.l	%d0
	jeq	9f
	move.w	#0x2000,%sr
	move.w	#0x8020,0xdff09a
	jbsr	tile_render		| screens made of text and pictures are finished here, with interrupts on
	move.w	#0x2200,%sr
	clr.w	rendering
9:	move.w	#0x2700,%sr
	move.w	#0x8020,0xdff09a
	movem.l	(%sp)+,%d0-%d7/%a0-%a6
	rte
irq_crash: move.w #0x2700,%sr
	movem.l	%d0-%d7/%a0-%a7,-(%sp)
	move.l	%sp,-(%sp)
	jbsr	crash
1:	bra.s	1b

| ---- engine calls. Every register is preserved unless noted; C gets a pointer to d0-d7/a0-a6
	.macro	HK name,func
	.globl	\name
\name:	movem.l	%d0-%d7/%a0-%a6,-(%sp)
#ifdef STATS
	move.l	tri,%d0
	addq.l	#8,%d0
	and.l	#255,%d0
	move.l	%d0,tri
	lea	tring,%a0
	add.l	%d0,%a0
	move.l	#\name,(%a0)+
	move.l	60(%sp),(%a0)
#ifdef WATCH
	cmp.w	#WATCHV,WATCH
	jeq	88f
	illegal
88:
#endif
#endif
	move.l	%sp,-(%sp)
	jbsr	\func
	addq.l	#4,%sp
	movem.l	(%sp)+,%d0-%d7/%a0-%a6
	rts
	.endm
	HK	h_dma,c_dma
	HK	h_remap,c_remap
	HK	h_vcopy,c_vcopy
	HK	h_fill,c_fill
	HK	h_clear,c_clear
	HK	h_drawmap,c_drawmap
	HK	h_rect,c_rect
	HK	h_setpos,c_setpos
	HK	h_setadr,c_setadr
	HK	h_fade1,c_fade
	.globl	h_fade,h_crowd,h_scroll,h_sndtick,asm_waits
h_fade:	tst.w	0x3d26.w			| no fade going on: the usual case
	jpl	h_fade1
	rts
h_crowd: move.b	0x3044.w,crowdvol
	rts
h_scroll: move.w 0x3d1e.w,hscr+2
	move.w	0x3d20.w,vscrB
	rts
h_sndtick: movem.l %d0-%d1/%a0-%a1,-(%sp)
	jbsr	c_sndtick
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
	rts
asm_waits: move.l %d2,-(%sp)			| (offsets of the bands, copper list, first wait, how many): four lines apart
	movem.l	8(%sp),%a0-%a1
	movem.l	16(%sp),%d0-%d1
	move.l	#0x4000000,%d2
	addq.l	#4,%a1
	move.l	%a2,-(%sp)
	jra	2f
	.balign	4
1:	move.w	(%a0)+,%a2
	add.l	%a2,%a2
	move.l	%d0,(%a1,%a2.l)
	add.l	%d2,%d0
2:	dbra	%d1,1b
	move.l	(%sp)+,%a2
	move.l	(%sp)+,%d2
	rts
	HK	h_palnow,c_palnow
	HK	h_sramw,c_sramw
	HK	h_sramr,c_sramr
	HK	h_sndstop,c_sndstop
	HK	h_tunestop,c_tunestop
	HK	h_sndplay,c_sndplay
	HK	h_quiet,c_quiet
	.globl	h_box
h_box:	movem.l	%d0-%d7/%a0-%a6,-(%sp)		| 119b8: draws a frame at the cursor and leaves the cursor below it
	move.l	%sp,-(%sp)
	jbsr	c_box
	addq.l	#4,%sp
	movem.l	(%sp)+,%d0-%d7/%a0-%a6
	rts
	.globl	trap_d0,trap_d3,trap_a1
trap_d0: movem.l %d0-%d1/%a0-%a1,-(%sp)
	jra	1f
trap_d3: movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w	%d3,%d0
1:	move.w	%d0,-(%sp)
	clr.w	-(%sp)
	jbsr	putcell
	addq.l	#4,%sp
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
	rte
trap_a1: movem.l %d0-%d1/%a0,-(%sp)
	move.w	(%a1)+,%d0
	move.l	%a1,-(%sp)
	move.w	%d0,-(%sp)
	clr.w	-(%sp)
	jbsr	putcell
	addq.l	#4,%sp
	move.l	(%sp)+,%a1
	movem.l	(%sp)+,%d0-%d1/%a0
	rte

	.globl	h_flip
h_flip:	movem.l	%d0-%d1/%a0-%a1,-(%sp)		| 15e6e: a finished picture goes on screen
	jbsr	c_flip
	tst.l	%d0
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
	jne	1f
	jsr	h_scroll
	jmp	rom0+0x15e72
1:	rts
| ---- put one 8x8 tile into a picture that is being composed: tcomp(tile, picture, outline, plane stride, shift, step)
	.macro	TC name flip
	.globl	\name
\name:	movem.l	%d2-%d7/%a2-%a4,-(%sp)
	movem.l	40(%sp),%a0-%a2
	move.l	52(%sp),%d5
	move.l	56(%sp),%d7
	move.l	60(%sp),%a3
	move.l	%d5,%d6
	add.l	%d5,%d6
	add.l	%d5,%d6			| three planes on
	lea	(%d6.l),%a4
	add.l	%d5,%a4			| one line on
	move.l	64(%sp),%d4			| lines, less one
	cmp.w	#8,%d7
	jeq	9f
1:	move.l	(%a0),%d0
	add.l	%a3,%a0
	jeq	3f
	.if \flip
	move.l	%d0,%d1
	lsr.l	#4,%d0
	and.l	#0x0f0f0f0f,%d0
	and.l	#0x0f0f0f0f,%d1
	lsl.l	#4,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#2,%d0
	and.l	#0x33333333,%d0
	and.l	#0x33333333,%d1
	lsl.l	#2,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#1,%d0
	and.l	#0x55555555,%d0
	and.l	#0x55555555,%d1
	add.l	%d1,%d1
	or.l	%d1,%d0
	.endif
	move.l	%d0,%d1
	swap	%d1
	or.w	%d0,%d1
	moveq	#0,%d2
	move.b	%d1,%d2
	lsr.w	#8,%d1
	or.b	%d1,%d2
	lsl.w	%d7,%d2
	move.w	(%a2),%d1
	move.w	%d1,%d3
	or.w	%d2,%d3
	move.w	%d3,(%a2)
	and.w	%d2,%d1
	jeq	2f
	not.w	%d2
	and.w	%d2,(%a1)
	and.w	%d2,(%a1,%d5.l)
	and.w	%d2,(%a1,%d5.l*2)
	and.w	%d2,(%a1,%d6.l)
2:	moveq	#0,%d1
	move.b	%d0,%d1
	lsl.w	%d7,%d1
	jeq	11f
	or.w	%d1,(%a1,%d6.l)
11:	lsr.l	#8,%d0
	moveq	#0,%d1
	move.b	%d0,%d1
	lsl.w	%d7,%d1
	jeq	12f
	or.w	%d1,(%a1,%d5.l*2)
12:	lsr.w	#8,%d0
	move.w	%d0,%d1
	lsl.w	%d7,%d1
	jeq	13f
	or.w	%d1,(%a1,%d5.l)
13:	swap	%d0
	lsl.w	%d7,%d0
	jeq	14f
	or.w	%d0,(%a1)
14:3:	add.l	%a4,%a1
	add.l	%a4,%a2
	dbra	%d4,1b
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts
9:					| on a byte boundary: whole bytes, no shifting
1:	move.l	(%a0),%d0
	add.l	%a3,%a0
	jeq	3f
	.if \flip
	move.l	%d0,%d1
	lsr.l	#4,%d0
	and.l	#0x0f0f0f0f,%d0
	and.l	#0x0f0f0f0f,%d1
	lsl.l	#4,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#2,%d0
	and.l	#0x33333333,%d0
	and.l	#0x33333333,%d1
	lsl.l	#2,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#1,%d0
	and.l	#0x55555555,%d0
	and.l	#0x55555555,%d1
	add.l	%d1,%d1
	or.l	%d1,%d0
	.endif
	move.l	%d0,%d1
	swap	%d1
	or.w	%d0,%d1
	move.w	%d1,%d2
	lsr.w	#8,%d2
	or.b	%d2,%d1				| its outline
	move.b	(%a2),%d2
	jne	4f
	move.b	%d1,(%a2)
	move.b	%d0,(%a1,%d6.l)
	lsr.w	#8,%d0
	move.b	%d0,(%a1,%d5.l*2)
	swap	%d0
	move.b	%d0,(%a1,%d5.l)
	lsr.w	#8,%d0
	move.b	%d0,(%a1)
3:	add.l	%a4,%a1
	add.l	%a4,%a2
	dbra	%d4,1b
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts
4:	or.b	%d1,%d2				| something there already: over it
	move.b	%d2,(%a2)
	not.b	%d1
	move.b	(%a1,%d6.l),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,(%a1,%d6.l)
	lsr.w	#8,%d0
	move.b	(%a1,%d5.l*2),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,(%a1,%d5.l*2)
	swap	%d0
	move.b	(%a1,%d5.l),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,(%a1,%d5.l)
	lsr.w	#8,%d0
	move.b	(%a1),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,(%a1)
	jra	3b
	.endm
	.macro	TS name flip
	.globl	\name
\name:	movem.l	%d2-%d7/%a2-%a4,-(%sp)
	movem.l	40(%sp),%a0-%a2
	move.l	52(%sp),%d5
	move.l	56(%sp),%d7
	move.l	60(%sp),%a3
	move.l	%d5,%d6			| second sprite of the pair
	moveq	#8,%d5
	move.l	64(%sp),%d4			| lines, less one
	cmp.w	#8,%d7
	jeq	9f
1:	move.l	(%a0),%d0
	add.l	%a3,%a0
	jeq	3f
	.if \flip
	move.l	%d0,%d1
	lsr.l	#4,%d0
	and.l	#0x0f0f0f0f,%d0
	and.l	#0x0f0f0f0f,%d1
	lsl.l	#4,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#2,%d0
	and.l	#0x33333333,%d0
	and.l	#0x33333333,%d1
	lsl.l	#2,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#1,%d0
	and.l	#0x55555555,%d0
	and.l	#0x55555555,%d1
	add.l	%d1,%d1
	or.l	%d1,%d0
	.endif
	move.l	%d0,%d1
	swap	%d1
	or.w	%d0,%d1
	moveq	#0,%d2
	move.b	%d1,%d2
	lsr.w	#8,%d1
	or.b	%d1,%d2
	lsl.w	%d7,%d2
	move.w	(%a2),%d1
	move.w	%d1,%d3
	or.w	%d2,%d3
	move.w	%d3,(%a2)
	and.w	%d2,%d1
	jeq	2f
	not.w	%d2
	and.w	%d2,(%a1)
	and.w	%d2,8(%a1)
	and.w	%d2,(%a1,%d6.l)
	and.w	%d2,8(%a1,%d6.l)
2:	moveq	#0,%d1
	move.b	%d0,%d1
	lsl.w	%d7,%d1
	jeq	15f
	or.w	%d1,8(%a1,%d6.l)
15:	lsr.l	#8,%d0
	moveq	#0,%d1
	move.b	%d0,%d1
	lsl.w	%d7,%d1
	jeq	16f
	or.w	%d1,(%a1,%d6.l)
16:	lsr.w	#8,%d0
	move.w	%d0,%d1
	lsl.w	%d7,%d1
	jeq	17f
	or.w	%d1,8(%a1)
17:	swap	%d0
	lsl.w	%d7,%d0
	jeq	10f
	or.w	%d0,(%a1)
10:3:	lea	16(%a1),%a1
	addq.l	#8,%a2
	dbra	%d4,1b
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts
9:					| on a byte boundary: whole bytes, no shifting
1:	move.l	(%a0),%d0
	add.l	%a3,%a0
	jeq	3f
	.if \flip
	move.l	%d0,%d1
	lsr.l	#4,%d0
	and.l	#0x0f0f0f0f,%d0
	and.l	#0x0f0f0f0f,%d1
	lsl.l	#4,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#2,%d0
	and.l	#0x33333333,%d0
	and.l	#0x33333333,%d1
	lsl.l	#2,%d1
	or.l	%d1,%d0
	move.l	%d0,%d1
	lsr.l	#1,%d0
	and.l	#0x55555555,%d0
	and.l	#0x55555555,%d1
	add.l	%d1,%d1
	or.l	%d1,%d0
	.endif
	move.l	%d0,%d1
	swap	%d1
	or.w	%d0,%d1
	move.w	%d1,%d2
	lsr.w	#8,%d2
	or.b	%d2,%d1				| its outline
	move.b	(%a2),%d2
	jne	4f
	move.b	%d1,(%a2)
	move.b	%d0,8(%a1,%d6.l)
	lsr.w	#8,%d0
	move.b	%d0,(%a1,%d6.l)
	swap	%d0
	move.b	%d0,8(%a1)
	lsr.w	#8,%d0
	move.b	%d0,(%a1)
3:	lea	16(%a1),%a1
	addq.l	#8,%a2
	dbra	%d4,1b
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts
4:	or.b	%d1,%d2				| something there already: over it
	move.b	%d2,(%a2)
	not.b	%d1
	move.b	8(%a1,%d6.l),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,8(%a1,%d6.l)
	lsr.w	#8,%d0
	move.b	(%a1,%d6.l),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,(%a1,%d6.l)
	swap	%d0
	move.b	8(%a1),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,8(%a1)
	lsr.w	#8,%d0
	move.b	(%a1),%d2
	and.b	%d1,%d2
	or.b	%d0,%d2
	move.b	%d2,(%a1)
	jra	3b
	.endm
	.section .low,"ax"
	.balign	4
	TC	tcomp 0
	TC	tcompf 1
	TS	tcomps 0
	TS	tcompsf 1
	.text
| ---- drawing lists. Three short loops, each small enough to run from the processor's 256-byte cache.
| Ent: w 8.b h 11.b xo 12 yo 14 pw 20 W2 22 mko 24, picture at 32
| Rec: im 0 d 4 ent 8 sh 12 wd 14 h 16 T 18.b over 19.b x 20 y 22 pw 24 lw 26 tov 28 (40 long): id 32 xw 34
	.globl	pal_burst
pal_burst: move.l %d2,-(%sp)			| 256 colours in one go
	move.l	8(%sp),%a0
	move.w	#0x0c20,%d1
	moveq	#7,%d2
1:	lea	0xdff180,%a1
	move.w	%d1,0xdff106
	moveq	#15,%d0
2:	move.l	(%a0)+,(%a1)+
	dbra	%d0,2b
	add.w	#0x2000,%d1
	dbra	%d2,1b
	move.l	(%sp)+,%d2
	rts
	.globl	asm_clip,asm_blits,asm_shared,asm_skaters,asm_rest,blit_kick
blit_kick: move.l bq,%a1
	PUBLISH
	rts
| ---- what the last picture in this buffer left in the shared plane is taken away while the processor sorts the players
| rget, rend: list of copies (36 bytes each: only a, d, modulos and size matter)
asm_rest: move.l rget,%a0				| finish the rest of them
	move.l	rend,%d1
	lea	0xdff040,%a1
3:	btst	#6,0xdff002
	jne	3b
	move.l	#0x9f00000,(%a1)
	moveq	#-1,%d0
	move.l	%d0,4(%a1)
	jra	2f
1:	btst	#6,0xdff002
	jne	1b
	move.l	16(%a0),0x10(%a1)
	move.l	20(%a0),0x14(%a1)
	move.l	28(%a0),0x24(%a1)
	move.l	32(%a0),0x1c(%a1)
	lea	36(%a0),%a0
2:	cmp.l	%d1,%a0
	jcs	1b
	move.l	%a0,rget
	rts
asm_skaters: movem.l %d2-%d7/%a2-%a6,-(%sp)	| the sixteen on the ice, back to front: where they are and which picture they need
	move.l	rget,%d0
	cmp.l	rend,%d0
	jeq	2f				| nothing to copy, or the buffer is still on screen
1:	btst	#6,0xdff002
	jne	1b
	move.l	#0x9f00000,0xdff040
	moveq	#-1,%d0
	move.l	%d0,0xdff044
2:
	lea	0x388a+16,%a6
	move.w	nit,%d0
	mulu.w	#12,%d0
	lea	items,%a5
	add.l	%d0,%a5
	move.w	0x3d1c.w,%d6
	move.w	0x3d18.w,%d5
	move.l	rget,%a4
	moveq	#15,%d7
	jra	.Lk1
	.balign	4
.Lkp:	btst	#6,0xdff002			| between two players: one more copy if the blitter is free
	jne	.Lkn
	cmp.l	rend,%a4
	jcc	.Lkn
	lea	0xdff050,%a0
	move.l	16(%a4),(%a0)
	move.l	20(%a4),4(%a0)
	move.l	28(%a4),0x14(%a0)
	move.l	32(%a4),0xc(%a0)
	lea	36(%a4),%a4
.Lkn:	subq.w	#1,%d7
	jmi	.Lke
.Lk1:	moveq	#0,%d0
	move.b	-(%a6),%d0
	lsl.w	#6,%d0
	lea	0x304a.w,%a0
	add.w	%d0,%a0
	move.w	24(%a0),%d2			| height above the ice
	jmi	.Lkp
	move.w	(%a0),%d3
	sub.w	%d6,%d3
	add.w	#0x90,%d3
	cmp.w	#0x120,%d3
	jhi	.Lkp
	move.w	20(%a0),%d4
	sub.w	%d5,%d4
	add.w	%d2,%d4
	asr.w	#1,%d2
	add.w	%d2,%d4
	add.w	#0x90,%d4
	cmp.w	#0x120,%d4
	jhi	.Lkp
	sub.w	#0x90-128,%d3			| x on the screen
	neg.w	%d4
	add.w	#0x90+112,%d4			| y
	move.w	6(%a0),%d1
	move.w	#0x7ff,%d2
	and.w	%d1,%d2
	jeq	.Lkp
	cmp.w	#845,%d2
	jhi	.Lkp
	and.w	#0xf800,%d1
	move.w	4(%a0),%d0
	eor.w	%d0,%d1				| attributes
	lea	sktab,%a1
	btst	#0,%d1
	jeq	2f
	tst.w	spron
	jeq	2f
	lea	sprok,%a2
	tst.b	(%a2,%d2.w)
	jeq	2f
	lea	sptab,%a1
2:	add.w	%d2,%d2
	add.w	%d2,%d2
	move.w	%d1,%d0
	rol.w	#5,%d0
	and.w	#3,%d0
	add.w	%d0,%d2
	moveq	#0,%d0
	move.w	(%a1,%d2.w*2),%d0
	jeq	.Lkslow
	lsl.l	#3,%d0
	add.l	#CACHE0,%d0
	move.l	%d0,%a2				| the picture
	move.w	%d1,%d0
	and.w	#0x6000,%d0
	cmp.w	18(%a2),%d0
	jne	.Lkslow
	and.w	#1,%d1
	move.b	10(%a2),%d0
	cmp.b	#2,%d0
	jeq	4f
	cmp.b	#3,%d0
	jne	3f
	cmp.b	9(%a2),%d1
	jne	.Lkslow
3:	move.b	9(%a2),%d1
4:	move.l	%a2,(%a5)+
	move.l	pic,28(%a2)
	move.w	%d3,(%a5)+
	move.w	%d4,(%a5)+
	move.w	%d1,(%a5)+
	sub.w	#0x304a,%a0
	move.w	%a0,%d0
	lsr.w	#7,%d0
	lea	lastp,%a1
	addq.w	#1,%d0
	move.w	%d0,(%a5)+			| whose picture
	mulu.w	#6,%d0
	lea	-6(%a1,%d0.w),%a1
	move.w	%d2,(%a1)+
	move.w	18(%a2),(%a1)+
	move.b	%d1,(%a1)
	addq.w	#1,nit
	jra	.Lkp
.Lkslow: move.l	%a4,rget
	move.w	%a0,%d0
	sub.w	#0x304a,%d0
	lsr.w	#7,%d0
	move.l	%d0,-(%sp)
	clr.w	(%sp)
	ext.l	%d4
	move.l	%d4,-(%sp)
	ext.l	%d3
	move.l	%d3,-(%sp)
	moveq	#0,%d0
	move.w	4(%a0),%d0
	move.l	%d0,-(%sp)
	move.w	6(%a0),%d0
	move.l	%d0,-(%sp)
	jbsr	skater
	lea	20(%sp),%sp
	move.w	nit,%d0
	mulu.w	#12,%d0
	lea	items,%a5
	add.l	%d0,%a5
	jra	.Lkp
.Lke:	move.l	%a4,rget
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	rts
asm_clip: movem.l %d2-%d7/%a2-%a6,-(%sp)		| (count, address of the top left corner)
	move.l	48(%sp),%d7
	lea	items,%a0
	lea	recs,%a1
	move.l	52(%sp),%a5
	jra	.Lcn
	.balign	4
.Lc1:	move.l	(%a0)+,%a2
	move.w	(%a0)+,%d0
	move.w	(%a0)+,%d1
	move.l	(%a0)+,%d2
	add.w	12(%a2),%d0			| x
	add.w	14(%a2),%d1			| y
	swap	%d2
	lsl.w	#8,%d2
	swap	%d2
	move.w	%d2,32(%a1)			| whose picture
	swap	%d2
	move.w	%d2,18(%a1)			| which team; nothing below it yet
	clr.w	30(%a1)
	moveq	#0,%d3
	move.b	11(%a2),%d3			| height
	lea	32(%a2),%a6
	moveq	#0,%d2				| words cut off at the left
	move.w	22(%a2),%a4			| bytes in a row
	tst.w	%d1
	jmi	.Lctop
.Lc2:	move.w	#224,%d4
	sub.w	%d1,%d4
	jle	.Lcn
	cmp.w	%d4,%d3
	jgt	.Lcbot
.Lc3:	move.w	20(%a2),%d6
	move.w	%d0,%d4
	jmi	.Lcleft
.Lc4:	moveq	#15,%d5
	and.w	%d4,%d5				| shift
	asr.w	#4,%d4				| word
	cmp.w	#16,%d4
	jge	.Lcn
	move.w	%d6,24(%a1)
	add.w	%d5,%d6
	add.w	#15,%d6
	lsr.w	#4,%d6				| words touched
	move.w	%d6,%d2
	add.w	%d4,%d2
	sub.w	#19,%d2
	jgt	.Lcright
.Lc5:	move.w	%d4,34(%a1)
	move.l	%a6,(%a1)+
	move.w	%d1,%d2
	add.w	%d2,%d2
	add.w	%d1,%d2
	lsl.w	#5,%d2				| y*96, below 32768
	add.w	%d4,%d2
	ext.l	%d2
	add.l	%d2,%d2
	add.l	%a5,%d2
	move.l	%d2,(%a1)+
	move.l	%a2,(%a1)+
	move.w	%d5,(%a1)+
	move.w	%d6,(%a1)+
	move.w	%d3,(%a1)+
	addq.l	#2,%a1
	move.w	%d0,(%a1)+
	move.w	%d1,(%a1)+
	addq.l	#2,%a1
	add.w	%d6,%d6
	cmp.w	%a4,%d6
	shi	%d4
	not.b	%d4
	ext.w	%d4
	move.w	%d4,(%a1)+			| last word: all or nothing
	lea	12(%a1),%a1
.Lcn:	dbra	%d7,.Lc1
	move.l	%a1,%d0
	sub.l	#recs,%d0
	divu.w	#40,%d0
	ext.l	%d0
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	rts
.Lctop:	add.w	%d1,%d3				| cut off at the top
	jle	.Lcn
	neg.w	%d1
	move.b	%d1,31(%a1)
	move.w	%a4,%d4
	lsl.w	#2,%d4
	cmp.b	#8,10(%a2)			| sprite layout: 16 bytes a row
	jne	1f
	lsr.w	#1,%d4
1:
	mulu.w	%d1,%d4
	add.l	%d4,%a6
	moveq	#0,%d1
	jra	.Lc2
.Lcbot:	move.w	%d4,%d3
	jra	.Lc3
.Lcleft: add.w	%d6,%d4				| x+width: is anything on screen?
	jle	.Lcn
	move.w	%d0,%d4
	cmp.w	#-48,%d4
	jge	.Lc4
.Lcl1:	add.w	#16,%d4				| more than three words off: drop whole words
	sub.w	#16,%d6
	addq.l	#2,%a6
	subq.l	#2,%a4				| fewer words left for the last-word test
	cmp.w	#-48,%d4
	jlt	.Lcl1
	move.w	%d4,%d0
	jra	.Lc4
.Lcright: sub.w	%d2,%d6
	jra	.Lc5

	.globl	zero_l,mask4
zero_l:	move.l	4(%sp),%a0			| (address, longwords)
	move.l	8(%sp),%d0
	moveq	#0,%d1
	lsr.l	#1,%d0
	jcc	2f
	move.l	%d1,(%a0)+
	jra	2f
	.balign	4
1:	move.l	%d1,(%a0)+
	move.l	%d1,(%a0)+
2:	dbra	%d0,1b
	rts
mask4:	movem.l	%d2-%d3/%a2-%a3,-(%sp)		| (outline, rows, words): one row in four is there; make the other three
	move.l	20(%sp),%a0
	move.l	24(%sp),%d0
	move.l	28(%sp),%d1
	move.l	%d1,%d2
	add.l	%d2,%d2
	jra	4f
	.balign	4
1:	lea	(%a0,%d2.l),%a1
	lea	(%a1,%d2.l),%a2
	lea	(%a2,%d2.l),%a3
	move.w	%d1,%d3
	jra	3f
3:	dbra	%d3,5f
	move.l	%a3,%a0
4:	dbra	%d0,1b
	movem.l	(%sp)+,%d2-%d3/%a2-%a3
	rts
5:	swap	%d0
	move.w	(%a0)+,%d0
	move.w	%d0,(%a1)+
	move.w	%d0,(%a2)+
	move.w	%d0,(%a3)+
	swap	%d0
	jra	3b
	.globl	asm_crowd
asm_crowd: movem.l %d2-%d4,-(%sp)		| (pieces, how many, camera y:x): the last one before that number that is on screen, or -1
	move.l	16(%sp),%a0
	move.l	20(%sp),%d0
	move.l	24(%sp),%d1
	move.w	%d1,%d2
	swap	%d1
	sub.w	#31,%d1				| -32 < y-cam < 224
	sub.w	#31,%d2
	lea	(%a0,%d0.l*8),%a0
	jra	2f
	.balign	4
1:	subq.l	#8,%a0
	move.w	2(%a0),%d3
	sub.w	%d1,%d3
	cmp.w	#255,%d3
	jcc	2f
	move.w	(%a0),%d4
	sub.w	%d2,%d4
	cmp.w	#287,%d4
	jcs	3f
2:	dbra	%d0,1b
	moveq	#-1,%d0
3:	movem.l	(%sp)+,%d2-%d4
	rts
	.globl	fan_scan
fan_scan: movem.l %d2-%d5/%a2-%a4,-(%sp)	| (wanted, there, columns, pairs, first column, how many more, list): cells in view that differ, at most FANN
	movem.l	32(%sp),%a0-%a2
	movem.l	44(%sp),%d1-%d3/%a3
	move.l	%a3,%a4
	move.l	%a0,%d5
	cmp.w	%d0,%d0				| "equal", or dbne stops before the first pair
	jra	2f
	.balign	4
1:	cmpm.l	(%a0)+,(%a1)+
2:	dbne	%d1,1b
	jeq	9f
	move.l	%a0,%d4				| one of two cells
	sub.l	%d5,%d4
	lsr.l	#1,%d4
	subq.w	#2,%d4
	move.w	-4(%a0),%d0
	cmp.w	-4(%a1),%d0
	jeq	3f
	moveq	#0,%d0
	move.b	(%a2,%d4.w),%d0
	sub.w	%d2,%d0
	cmp.w	%d3,%d0
	jhi	3f
	move.w	%d4,(%a3)+
3:	move.w	-2(%a0),%d0
	cmp.w	-2(%a1),%d0
	jeq	4f
	moveq	#0,%d0
	move.b	1(%a2,%d4.w),%d0
	sub.w	%d2,%d0
	cmp.w	%d3,%d0
	jhi	4f
	addq.w	#1,%d4
	move.w	%d4,(%a3)+
4:	move.l	%a3,%d0
	sub.l	%a4,%d0
	cmp.w	#FANN*2-4,%d0			| room for two more?
	jhi	9f
	cmp.w	%d0,%d0
	jra	2b
9:	move.l	%a3,%d0
	sub.l	%a4,%d0
	lsr.l	#1,%d0
	movem.l	(%sp)+,%d2-%d5/%a2-%a4
	rts
	.globl	asm_occ
asm_occ: movem.l %d2-%d7/%a2-%a3,-(%sp)		| (count): what lies on top of what
	lea	occ,%a3
	moveq	#15,%d0
1:	clr.l	(%a3)+				| occ and occT follow each other
	clr.l	(%a3)+
	clr.l	(%a3)+
	clr.l	(%a3)+
	dbra	%d0,1b
	move.l	36(%sp),%d7
	lea	recs,%a1
	lea	occ,%a3
	jra	.Lon
	.balign	4
.Lo1:	tst.b	30(%a1)
	jne	.Lo9
	move.w	14(%a1),%d6
	move.w	20(%a1),%d4
	asr.w	#4,%d4
	moveq	#-1,%d2
	lsl.l	%d6,%d2
	not.l	%d2
	addq.w	#3,%d4
	lsl.l	%d4,%d2				| the columns it covers
	move.w	22(%a1),%d1
	move.w	16(%a1),%d3
	add.w	%d1,%d3
	subq.w	#1,%d3
	lsr.w	#3,%d1
	lsr.w	#3,%d3
	sub.w	%d1,%d3
	lea	(%a3,%d1.w*4),%a2
	moveq	#0,%d4
	moveq	#0,%d5
	tst.b	18(%a1)
	jne	.Lo7
.Lo6:	move.l	(%a2),%d0
	or.l	%d0,%d4
	or.l	%d2,%d0
	or.l	128(%a2),%d5
	move.l	%d0,(%a2)+
	dbra	%d3,.Lo6
	jra	.Lo8
.Lo7:	move.l	(%a2),%d0
	or.l	%d0,%d4
	or.l	%d2,%d0
	or.l	%d2,128(%a2)
	move.l	%d0,(%a2)+
	dbra	%d3,.Lo7
.Lo8:	and.l	%d2,%d5
	sne	28(%a1)
	move.l	%d2,%d5
	add.l	%d5,%d5
	or.l	%d2,%d5
	lsr.l	#1,%d2
	or.l	%d2,%d5
	and.l	%d4,%d5
	sne	29(%a1)				| something within a word of it
	add.l	%d2,%d2
	and.l	%d2,%d4
	sne	19(%a1)
.Lo9:	lea	40(%a1),%a1
.Lon:	dbra	%d7,.Lo1
	movem.l	(%sp)+,%d2-%d7/%a2-%a3
	rts


| the list may only start once the old players have been erased; until then every new entry is a chance to start the next erasure
	.macro	NEXT
	tst.w	hold
	jne	8f
	move.l	clget,%a2
	cmp.l	clend,%a2
	jeq	7f
	btst	#6,0xdff002
	jne	8f
	move.l	(%a2)+,0xdff054
	move.w	2(%a2),0xdff066
	addq.l	#4,%a2
	move.l	(%a2)+,0xdff05c
	move.l	%a2,clget
	jra	8f
7:	PUBLISH
8:
	.endm
asm_blits: movem.l %d2-%d7/%a2-%a4,-(%sp)		| (count): one blit each
	move.l	40(%sp),%d7
	lea	recs,%a0
	move.l	bq,%a1
	jra	.Lbn
	.balign	4
.Lb1:	tst.b	30(%a0)				| shown by a sprite
	jne	.Lbs
	move.l	(%a0),%d0			| picture
	move.l	4(%a0),%d1			| screen
	move.l	8(%a0),%a3
	moveq	#0,%d2
	move.w	12(%a0),%d2
	ror.l	#4,%d2				| shift for the outline
	move.w	14(%a0),%d3			| words
	moveq	#0,%d4
	move.w	16(%a0),%d4
	lsl.w	#2,%d4
	swap	%d4
	move.w	%d3,%d4				| size
	add.w	%d3,%d3
	moveq	#48,%d5
	sub.w	%d3,%d5				| screen modulo
	move.w	22(%a3),%d6
	sub.w	%d3,%d6				| picture modulo
	move.w	%d6,%d3
	swap	%d3
	move.w	%d5,%d3
	cmp.b	#8,10(%a3)
	jeq	.Lb3
	tst.b	19(%a0)
	jne	.Lb2
	add.l	#0x9f00000,%d2			| nothing underneath: plain copy
	move.l	%d2,(%a1)+
	moveq	#-1,%d2
	move.w	26(%a0),%d2
	move.l	%d2,(%a1)+
	addq.l	#8,%a1
	move.l	%d0,(%a1)+
	move.l	%d1,(%a1)+
	addq.l	#4,%a1
	move.l	%d3,(%a1)+
	move.l	%d4,(%a1)+
	NEXT
	lea	40(%a0),%a0
	dbra	%d7,.Lb1
	jra	.Lbe
.Lb2:	move.l	%d2,%a4				| cut out by its outline
	swap	%d2
	add.l	%a4,%d2
	add.l	#0xfca0000,%d2
	move.l	%d2,(%a1)+
	moveq	#-1,%d2
	move.w	26(%a0),%d2
	move.l	%d2,(%a1)+
	move.l	%d1,(%a1)+
	move.l	%d0,(%a1)+
	add.l	24(%a3),%d0
	move.l	%d0,(%a1)+
	move.l	%d1,(%a1)+
	move.w	%d5,(%a1)+
	move.w	%d6,(%a1)+
	move.l	%d3,(%a1)+
	move.l	%d4,(%a1)+
	NEXT
.Lbs:	lea	40(%a0),%a0
.Lbn:	dbra	%d7,.Lb1
.Lbe:	move.l	%a1,bq
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts

.Lb3:	move.l	%a1,bq
	move.l	%a0,-(%sp)
	move.l	%a0,-(%sp)
	jbsr	blit_pose
	addq.l	#4,%sp
	move.l	(%sp)+,%a0
	move.l	bq,%a1
	NEXT
	jra	.Lbs

asm_shared: movem.l %d2-%d7/%a2-%a6,-(%sp)		| (count, erase list, buffer, camera y:x): the plane shared by rink and players
	move.l	48(%sp),%d7
	move.l	52(%sp),%a2
	lea	recs,%a0
	lea	0xdff040,%a1
	move.l	#0x100000+3*0xaa00+8,%a5
	tst.l	56(%sp)
	jeq	1f
	add.l	#0xaa00,%a5
1:	move.l	60(%sp),%a6
	jra	.Lsn
	.balign	4
.Ls1:	tst.b	30(%a0)
	jne	.Lsx
	move.l	%a6,%d1
	moveq	#0,%d0
	move.w	%d1,%d0
	swap	%d1
	add.w	20(%a0),%d0			| x on the rink
	add.w	22(%a0),%d1			| y on the rink
	tst.b	18(%a0)
	jne	.Ls4
	tst.b	28(%a0)
	jne	.Ls4
	move.w	%d0,%d2				| would the rink's own use of the plane show through?
	jpl	2f
	moveq	#0,%d2
2:	lsr.w	#4,%d2
	moveq	#-1,%d3
	lsl.l	%d2,%d3
	move.w	%d0,%d2
	add.w	24(%a0),%d2
	subq.w	#1,%d2
	jmi	.Lsx
	lsr.w	#4,%d2
	moveq	#-2,%d4
	lsl.l	%d2,%d4
	not.l	%d4
	and.l	%d4,%d3
	move.w	%d1,%d2
	move.w	%d1,%d4
	add.w	16(%a0),%d4
	subq.w	#1,%d4
	lsr.w	#3,%d2
	lsr.w	#3,%d4
	sub.w	%d2,%d4
	lea	tn,%a3
	lea	(%a3,%d2.w*4),%a3
	moveq	#0,%d2
3:	or.l	(%a3)+,%d2
	dbra	%d4,3b
	and.l	%d3,%d2
	jne	.Ls4
.Lsx:	lea	40(%a0),%a0
	dbra	%d7,.Ls1
	jra	.Lse
.Ls4:	moveq	#0,%d2
	move.w	%d0,%d2
	and.w	#15,%d2				| shift
	move.w	24(%a0),%d3
	add.w	%d2,%d3
	add.w	#15,%d3
	lsr.w	#4,%d3				| words
	ror.l	#4,%d2
	ext.l	%d1
	lsl.l	#6,%d1
	asr.w	#4,%d0
	ext.l	%d0
	add.l	%d0,%d0
	add.l	%d0,%d1
	add.l	%a5,%d1				| address
	move.l	8(%a0),%a3
	move.w	22(%a3),%d5			| bytes in a row
	tst.b	18(%a0)
	jeq	5f
	add.l	#0x00f00000,%d2
5:	add.l	#0xb0a0000,%d2
	move.l	%d2,%d6
	moveq	#-1,%d2
	move.w	%d3,%d4
	add.w	%d4,%d4
	cmp.w	%d5,%d4
	jls	6f
	clr.w	%d2
6:	move.l	%d2,%a4
	move.l	(%a0),%d0
	add.l	24(%a3),%d0
	cmp.b	#8,10(%a3)			| sprite layout: outline of 8 bytes a row
	jne	8f
	moveq	#0,%d2
	move.b	31(%a0),%d2
	lsl.w	#3,%d2
	sub.l	%d2,%d0
	moveq	#2,%d5
8:	moveq	#64,%d2
	sub.w	%d4,%d2
	lsl.w	#2,%d5
	sub.w	%d4,%d5
	swap	%d5
	move.w	%d2,%d5
4:	btst	#6,0xdff002
	jne	4b
	move.l	%d6,(%a1)
	move.l	%a4,4(%a1)
	move.l	%d1,8(%a1)
	move.l	%d0,16(%a1)
	move.l	%d1,20(%a1)
	move.w	%d2,32(%a1)
	move.l	%d5,36(%a1)
	move.w	16(%a0),28(%a1)
	move.w	%d3,30(%a1)
	lea	16(%a2),%a2			| erase: copy back from the clean plane
	move.l	%d1,%d0
	add.l	#2*0xaa00,%d0
	tst.l	56(%sp)
	jeq	7f
	sub.l	#0xaa00,%d0
7:	move.l	%d0,(%a2)+
	move.l	%d1,(%a2)+
	addq.l	#4,%a2
	move.w	%d2,(%a2)+
	move.w	%d2,(%a2)+
	move.w	16(%a0),(%a2)+
	move.w	%d3,(%a2)+
	lea	40(%a0),%a0
.Lsn:	dbra	%d7,.Ls1
.Lse:
	move.l	%a2,%d0
	sub.l	52(%sp),%d0
	divu.w	#36,%d0
	ext.l	%d0
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	rts
| ---- parts of the game's logic that run for every man on the ice, written again for the 68020: the usual case is settled here in
| short code, everything else goes to the original
	.globl	h_move
h_move:	clr.w	0x3fa0.w			| 138ac: a player has moved to d2,d3: boards, other players, order from back to front
	btst	#7,0x42ec.w
	jeq	1f
	exg	%d2,%d3
1:	movem.l	%d5-%d6,-(%sp)
	btst	#2,0x62(%a3)
	jne	.Lm9
	move.l	0x4a(%a3),0x3d22.w
	move.w	(%a3),%d0			| well inside the rink?
	move.w	0x14(%a3),%d1
	move.w	#0x88,%d4
	sub.w	0x4a(%a3),%d4
	cmp.w	%d4,%d0
	jge	.Lm1s
	neg.w	%d4
	cmp.w	%d4,%d0
	jle	.Lm1s
	move.w	#0x12a-0x40,%d5
	sub.w	0x4c(%a3),%d5
	cmp.w	%d5,%d1
	jge	.Lm1s
	neg.w	%d5
	cmp.w	%d5,%d1
	jle	.Lm1s
	bclr	#4,0x64(%a3)
.Lm2:	move.l	0x4e(%a3),%d4
	jne	.Lm3
	cmp.w	#0xb,0x52(%a3)
	jgt	.Lm3
	move.l	#0x10001,0x3d22.w		| the same for the blade of the stick
	move.w	6(%a3),%d4
	jle	3f
	add.w	%d4,%d4
	lea	rom0+0xa44c8,%a1
	add.w	%d4,%a1
	move.b	(%a1)+,%d4
	ext.w	%d4
	move.b	(%a1),%d5
	ext.w	%d5
	move.b	4(%a3),%d6
	btst	#3,%d6
	jeq	1f
	neg.w	%d4
1:	btst	#4,%d6
	jne	2f
	neg.w	%d5
2:	btst	#7,0x42ec.w
	jeq	1f
	exg	%d4,%d5
	neg.w	%d5
1:	add.w	(%a3),%d4
	add.w	0x14(%a3),%d5
	jra	4f
3:	move.w	(%a3),%d4
	move.w	0x14(%a3),%d5
4:	add.w	#0x86,%d4
	cmp.w	#0x10c,%d4
	jhi	.Lm2s
	add.w	#0xe8,%d5
	cmp.w	#0x1d0,%d5
	jhi	.Lm2s
	bclr	#4,0x64(%a3)
.Lm3:	move.l	(%sp),%d5			| (some of the old routines read what others left in the registers)
	btst	#5,0x63(%a3)			| anybody within reach?
	jne	.Lm9
	move.w	0x52(%a3),%d0
	cmp.w	#0xb,%d0
	jgt	.Lm9
	add.w	%d0,%d0
	lea	0x386a.w,%a0
	lea	0x388a.w,%a1
	lea	0x384a.w,%a2
	move.w	(%a0,%d0.w),%d1
1:	cmp.w	#15,%d1
	jeq	2f
	moveq	#0,%d4
	move.b	1(%a1,%d1.w),%d4
	move.w	(%a2,%d4.w),%d5
	sub.w	%d3,%d5
	cmp.w	#16,%d5
	jgt	2f
	jbsr	.Lnear
	addq.w	#1,%d1
	jra	1b
2:	move.w	(%a0,%d0.w),%d1
	jeq	.Lm9
3:	moveq	#0,%d4
	move.b	-1(%a1,%d1.w),%d4
	move.w	%d3,%d5
	sub.w	(%a2,%d4.w),%d5
	cmp.w	#16,%d5
	jgt	.Lm9
	jbsr	.Lnear
	subq.w	#1,%d1
	jne	3b
.Lm9:	addq.l	#4,%sp
	move.l	(%sp)+,%d6
	tst.w	0x3fa0.w
	jne	.Lmback
	move.w	0x52(%a3),%d0			| keep the list sorted by distance
	add.w	%d0,%d0
	lea	0x386a.w,%a0
	lea	0x388a.w,%a1
	lea	0x384a.w,%a2
	move.w	(%a0,%d0.w),%d1
1:	cmp.w	#15,%d1
	jeq	2f
	moveq	#0,%d4
	move.b	1(%a1,%d1.w),%d4
	cmp.w	(%a2,%d4.w),%d3
	jle	2f
	addq.w	#1,(%a0,%d0.w)
	subq.w	#1,(%a0,%d4.w)
	move.b	%d4,(%a1,%d1.w)
	move.b	%d0,1(%a1,%d1.w)
	addq.w	#1,%d1
	jra	1b
2:	tst.w	%d1
	jeq	4f
3:	moveq	#0,%d4
	move.b	-1(%a1,%d1.w),%d4
	cmp.w	(%a2,%d4.w),%d3
	jge	4f
	subq.w	#1,(%a0,%d0.w)
	addq.w	#1,(%a0,%d4.w)
	move.b	%d4,(%a1,%d1.w)
	move.b	%d0,-1(%a1,%d1.w)
	subq.w	#1,%d1
	jne	3b
4:	move.w	%d3,(%a2,%d0.w)
	rts
.Lmback: move.w	0x1c(%a3),(%a3)			| no room: stay where you were
	move.w	0x20(%a3),0x14(%a3)
	rts
.Lm1s:	movem.l	%d0-%d7,-(%sp)
	move.w	%d0,%d2
	move.w	%d1,%d3
	jsr	rom0+0x1454c
	movem.l	(%sp)+,%d0-%d7
	jra	.Lm2
.Lm2s:	movem.l	%d0-%d7,-(%sp)
	move.w	%d4,%d2
	sub.w	#0x86,%d2
	move.l	%a3,-(%sp)
	jsr	rom0+0x106e0
	move.w	(%a3),%d2
	move.w	0x14(%a3),%d3
	add.w	%d0,%d2
	add.w	%d1,%d3
	jsr	rom0+0x1454c
	movem.l	(%sp)+,%d0-%d7
	jra	.Lm3
	.globl	h_record
h_record: move.l 0x3036.w,%a0			| a918: where everybody is, for the replay
	movem.l	%d3-%d4/%a4,-(%sp)
	lea	0x304a.w,%a4
	moveq	#15,%d2
	move.w	#0x3ff,%d3
	move.w	#0x1800,%d4
1:	moveq	#0,%d1
	move.w	0x14(%a4),%d1
	lsl.w	#6,%d1
	lsl.l	#4,%d1
	move.w	(%a4),%d0
	and.w	%d3,%d0
	or.w	%d0,%d1
	swap	%d1
	movem.w	4(%a4),%d0/%a1
	and.w	%d4,%d0
	lsl.w	#3,%d0
	or.w	%d0,%d1
	move.w	%a1,%d0
	lsl.w	#4,%d0
	or.w	%d0,%d1
	swap	%d1
	move.l	%d1,(%a0)+
	lea	0x80(%a4),%a4
	dbra	%d2,1b
	movem.l	(%sp)+,%d3-%d4/%a4
	jmp	rom0+0xa958
	.globl	h_turn
h_turn:	tst.w	0x34(%a3)			| 10750: a3: player, d0: where he wants to go (0 to 7, or 8 and up: nowhere)
	jeq	.Ltkeep
	move.w	#0x50c,%d1
	move.b	0x62(%a3),%d3
	btst	#4,%d3				| skating backwards?
	jeq	1f
	move.w	#0xa60,%d1
1:	and.w	#15,%d0
	cmp.w	#7,%d0
	jgt	.Ltnone
	movem.w	%d0-%d1,-(%sp)
	move.w	%d0,%d2
	move.w	0x52(%a3),%d4
	cmp.w	0x37aa.w,%d4			| he has the puck
	jeq	.Ltfwd
	move.w	0x374a.w,%d0			| from him to the puck
	sub.w	(%a3),%d0
	move.b	0x3774.w,%d1
	ext.w	%d1
	add.w	0x375e.w,%d1
	move.w	0x14(%a3),%d4
	sub.w	%d4,%d1
	tst.b	%d3
	jmi	2f
	neg.w	%d0
	neg.w	%d1
	neg.w	%d4
	eor.w	#4,%d2
2:	btst	#4,%d3
	jne	.Ltback
	tst.w	%d4
	jpl	.Ltfwd
	cmp.w	#4,%d2
	jne	.Ltfwd
	jbsr	.Ltdir
	addq.w	#1,%d0
	and.w	#7,%d0
	cmp.w	#2,%d0
	jhi	.Ltfwd
	move.w	0x28(%a3),%d0			| which way he is moving
	move.w	0x2a(%a3),%d1
	move.w	%d0,%d4
	or.w	%d1,%d4
	jeq	3f
	jbsr	.Ltdir
	sub.w	(%sp),%d0
	addq.w	#1,%d0
	and.w	#7,%d0
	cmp.w	#2,%d0
	jhi	.Ltgo
3:	bset	#4,0x62(%a3)
	jra	.Ltgo
.Ltback: subq.w	#3,%d2
	and.w	#7,%d2
	cmp.w	#2,%d2
	jhi	.Ltfwd
	jbsr	.Ltdir
	addq.w	#2,%d0
	and.w	#7,%d0
	cmp.w	#4,%d0
	jls	.Ltgo
.Ltfwd:	bclr	#4,0x62(%a3)
.Ltgo:	movem.w	(%sp)+,%d0-%d1
	move.w	0x54(%a3),%d2
	sub.w	%d2,%d0
	and.w	#7,%d0
	lea	rom0+0x108fa,%a0
	add.w	%d0,%d0
	tst.w	(%a0,%d0.w)
	jeq	4f
	jmp	rom0+0x1087e
4:	jmp	rom0+0x10b0a
.Ltkeep: jmp	rom0+0x1090a			| the goalkeepers
.Ltnone: jmp	rom0+0x10776
.Ltdir:	move.w	%d0,%d4				| direction of (d0,d1): 0 to 7, 8 for none
	or.w	%d1,%d4
	jeq	8f
	moveq	#0,%d4
	tst.w	%d0
	jpl	1f
	neg.w	%d0
	moveq	#1,%d4
1:	tst.w	%d1
	jpl	2f
	neg.w	%d1
	addq.w	#2,%d4
2:	add.w	%d1,%d1
	cmp.w	%d1,%d0
	jhi	3f
	addq.w	#4,%d4
3:	lsr.w	#1,%d1
	add.w	%d0,%d0
	cmp.w	%d0,%d1
	jhi	4f
	addq.w	#8,%d4
4:	lea	rom0+0x106d0,%a0
	moveq	#0,%d0
	move.b	(%a0,%d4.w),%d0
	rts
8:	moveq	#8,%d0
	rts
	.globl	h_skate
h_skate: add.w	%d2,%d2				| 10bc2: a3: player, d2: direction he pushes in, d7: sixtieths; new speed, up to what he is good for
	add.w	%d2,%d2
	lea	rom0+0x10e64,%a0
	movem.w	(%a0,%d2.w),%d0-%d1
	move.w	0x50(%a3),%d2			| not into the boards or another player
	jeq	1f
	eor.w	%d0,%d2
	jpl	1f
	moveq	#0,%d0
1:	move.w	0x4e(%a3),%d2
	jeq	2f
	eor.w	%d1,%d2
	jmi	2f
	moveq	#0,%d1
2:	moveq	#0,%d2
	btst	#1,0x42fe.w
	jne	3f
	btst	#6,0x42fc.w
	jeq	4f
3:	moveq	#2,%d2
4:	move.l	%d2,%a0
	moveq	#0,%d3
	move.b	0x67(%a3),%d3
	lsr.w	#2,%d3
	moveq	#0x40,%d2
	sub.w	%d3,%d2
	move.b	0x68(%a3),%d3
	add.b	%d3,%d2
	add.w	%a0,%d2
	tst.w	0x34(%a3)
	jne	6f
	add.b	%d3,%d2
	add.w	#0x10,%d2
	asr.w	#1,%d2
	muls.w	%d2,%d0
	muls.w	%d2,%d1
	asr.l	#5,%d0
	asr.l	#5,%d1
	muls.w	%d7,%d0
	muls.w	%d7,%d1
	btst	#3,0x62(%a3)
	jeq	7f
	move.w	0x37aa.w,%d2
	cmp.w	0x52(%a3),%d2
	jne	7f
	asr.w	#1,%d0				| goalkeeper with the puck
	asr.w	#1,%d1
	jra	7f
6:	asr.w	#1,%d2
	muls.w	%d2,%d0
	muls.w	%d2,%d1
	asr.l	#5,%d0
	asr.l	#5,%d1
	muls.w	%d7,%d0
	muls.w	%d7,%d1
7:	add.w	0x28(%a3),%d0
	add.w	0x2a(%a3),%d1
	swap	%d0				| keep both
	move.w	%d1,%d0
	move.l	%d0,%a1
	swap	%d0
	move.w	%d0,%d3
	muls.w	%d3,%d3
	muls.w	%d1,%d1
	add.l	%d1,%d3
	moveq	#0,%d2
	move.b	0x69(%a3),%d2
	move.w	%a0,%d0
	jeq	8f
	addq.b	#2,%d2
	cmp.b	#0x1e,%d2
	jle	8f
	moveq	#0x1e,%d2
8:	move.w	%d2,%d0				| bit 0: half way to the next entry
	lsr.w	#1,%d2
	btst	#4,0x42fc.w
	jeq	1f
	moveq	#12,%d1				| not tired: 0x1000
	lsl.l	%d1,%d2
	jra	3f
1:	lea	0x46ce+0x32,%a2
	btst	#6,0x62(%a3)
	jeq	2f
	lea	0x364(%a2),%a2
2:	move.b	0x66(%a3),%d1
	ext.w	%d1
	mulu.w	(%a2,%d1.w*2),%d2
3:	lsl.l	#4,%d2
	swap	%d2
	and.w	#15,%d2
	lea	rom0+0x10d76,%a2
	lea	(%a2,%d2.w*4),%a2
	cmp.w	#15,%d2
	jeq	4f
	btst	#0,%d0
	jeq	4f
	move.l	(%a2)+,%d1
	move.l	(%a2),%d2
	sub.l	%d1,%d2
	asr.l	#1,%d2
	add.l	%d1,%d2
	jra	5f
4:	move.l	(%a2),%d2
5:	btst	#6,0x63(%a3)
	jeq	6f
	lsr.l	#3,%d2
6:	tst.w	0x34(%a3)
	jne	7f
	move.w	0x37aa.w,%d0
	cmp.w	0x52(%a3),%d0
	jne	7f
	asr.l	#1,%d2
7:	cmp.l	%d2,%d3
	jhi	8f
	move.l	%a1,0x28(%a3)
8:	tst.w	0x5058.w
	jne	9f
#ifdef DET
	move.w	0x5066.w,%d0
#else
	move.w	0xdff006,%d0
#endif
	and.w	#0x7f,%d0
	jne	9f
	jmp	rom0+0x10d3c			| now and then he gets more tired
9:	rts
	.globl	h_players,h_play86,h_play7c
h_players: lea	0x304a.w,%a3			| aa72: one after the other; d7: sixtieths of a second gone by
.Lp1:	move.l	(%a3),0x1c(%a3)
	move.l	0x14(%a3),0x20(%a3)
	move.l	0x18(%a3),0x24(%a3)
	btst	#5,0x64(%a3)
	jeq	h_play86
	jmp	rom0+0xaa90			| comes back below
h_play86: tst.w	0x34(%a3)
	jmi	.Lpend
	move.w	0x52(%a3),%d0
	cmp.w	0x37aa.w,%d0
	jeq	1f
	and.b	#0xfc,0x64(%a3)
1:	move.w	0x58(%a3),%d0			| aee4: which picture of the movement
	jne	2f
	bclr	#5,0x62(%a3)
	bclr	#1,0x63(%a3)
	jra	.Lpa
2:	lea	rom0+0x20b1c,%a0
	add.w	%d0,%a0
	move.w	0x10(%a0),%d1
	move.w	0x54(%a3),%d0
	btst	#7,0x42ec.w
	jeq	3f
	cmp.w	#12,0x52(%a3)
	jge	3f
	subq.w	#2,%d0
	and.w	#7,%d0
3:	btst	#3,4(%a3)
	jeq	4f
	neg.w	%d0
	addq.w	#8,%d0
	and.w	#7,%d0
4:	add.w	(%a0,%d0.w*2),%a0
	move.w	0x5a(%a3),%d0
	add.w	%d0,%a0
	move.w	(%a0)+,%d2
	move.w	0x5c(%a3),%d0
	jmi	5f
	sub.w	%d7,%d0
	jpl	6f
	addq.w	#4,0x5a(%a3)
	addq.l	#4,%a0
	tst.w	-4(%a0)
	jpl	5f
	sub.w	0x5a(%a3),%a0			| from the start again
	clr.w	0x5a(%a3)
	bclr	#5,0x62(%a3)
	bclr	#1,0x63(%a3)
	bclr	#5,0x64(%a3)
	btst	#0,%d1
	jne	5f
	clr.w	0x58(%a3)
5:	move.w	(%a0),%d0
	jpl	6f
	neg.w	%d0
6:	move.w	%d0,0x5c(%a3)
	sub.b	%d7,0x65(%a3)
	jpl	.Lpa
	clr.b	0x65(%a3)
	cmp.w	6(%a3),%d2
	jeq	.Lpa
	move.w	%d2,6(%a3)
	move.b	#4,0x65(%a3)
.Lpa:	sub.b	%d7,0x5e(%a3)
	jpl	1f
	clr.b	0x5e(%a3)
1:	sub.b	%d7,0x5f(%a3)
	jpl	1f
	clr.b	0x5f(%a3)
1:	btst	#6,0x42f0.w
	jeq	1f
	moveq	#0,%d0
	move.b	0x66(%a3),%d0
	jmi	1f
	add.w	%d0,%d0
	add.w	#0x136,%d0
	jsr	rom0+0x13040
	addq.w	#1,(%a2,%d0.w)
1:	move.w	0x58(%a3),%d0
	cmp.w	#0x145c,%d0
	jeq	.Lpc
	cmp.w	#0x1af4,%d0
	jeq	.Lpc
	moveq	#0x11,%d4			| gliding over the ice
	tst.w	0x506e.w
	jeq	1f
	moveq	#0x16,%d4
1:	mulu.w	%d7,%d4
	tst.w	0x18(%a3)
	jne	5f
	moveq	#6,%d2
	btst	#0,0x62(%a3)
	jeq	1f
	moveq	#9,%d2
1:	move.w	0x28(%a3),%d0
	jeq	3f
	move.w	%d0,%d1
	asr.w	%d2,%d1
	jne	2f
	moveq	#1,%d1
2:	sub.w	%d1,%d0
	move.w	%d0,0x28(%a3)
	muls.w	%d4,%d0
	add.l	%d0,(%a3)
3:	move.w	0x2a(%a3),%d0
	jeq	6f
	move.w	%d0,%d1
	asr.w	%d2,%d1
	jne	2f
	moveq	#1,%d1
2:	sub.w	%d1,%d0
	move.w	%d0,0x2a(%a3)
	muls.w	%d4,%d0
	add.l	%d0,0x14(%a3)
	jra	6f
5:	move.w	0x28(%a3),%d0
	muls.w	%d4,%d0
	add.l	%d0,(%a3)
	move.w	0x2a(%a3),%d0
	muls.w	%d4,%d0
	add.l	%d0,0x14(%a3)
6:	tst.w	0x18(%a3)
	jmi	.Lpc
	jne	5f
	tst.w	0x2c(%a3)
	jeq	.Lpc
5:	add.w	%d4,%d4				| in the air
	sub.w	%d4,0x2c(%a3)
	add.w	%d4,%d4
	sub.w	%d4,0x2c(%a3)
	lsr.w	#2,%d4
	move.w	0x2c(%a3),%d0
	muls.w	%d4,%d0
	add.l	%d0,0x18(%a3)
	jpl	.Lpc
	clr.l	0x18(%a3)
	neg.w	0x2c(%a3)
	asr.w	0x2c(%a3)
	moveq	#5,%d0
	sub.b	0x2c(%a3),%d0
	jpl	6f
	clr.w	%d0
6:	cmp.w	#3,%d0
	jhi	.Lpc
	add.w	#0x2c,%d0
	move.w	%d0,-(%sp)
	jsr	rom0+0x11132
.Lpc:	move.w	0x52(%a3),%d6
	cmp.w	0x37aa.w,%d6
	jne	1f
	btst	#0,0x63(%a3)
	jne	1f
	btst	#7,0x42ec.w
	jne	1f
	moveq	#-2,%d4
	jsr	rom0+0xc656
1:	btst	#0,0x42ee.w
	jne	3f
	tst.w	0x5412.w
	jeq	3f
	subq.w	#1,0x5412.w
	jeq	2f
	jpl	3f
2:	clr.w	0x5412.w
	move.l	#0x11111111,0x3f06.w
3:	cmp.w	0x4320.w,%d6			| somebody's own man?
	jne	4f
	jsr	rom0+0x11340
	moveq	#0,%d4
	jra	5f
4:	cmp.w	0x4322.w,%d6
	jne	6f
	jsr	rom0+0x11358
	moveq	#2,%d4
5:	move.w	#0xffff,0x4318.w
	jsr	rom0+0xb0e8
6:	cmp.w	#0xb,%d6
	jgt	h_play7c
	move.l	0x432c.w,%d0
	jeq	h_play7c
	jmp	rom0+0xad4a			| more than one player at the joysticks; comes back below
h_play7c: move.w 0x36(%a3),%d0
	moveq	#0,%d1
	move.b	0x38(%a3,%d0.w),%d1
	lsl.w	#2,%d1
	lea	rom0+0x18d7c,%a0
	move.l	(%a0,%d1.w),%a0
	lea	0x46ce.w,%a2
	lea	0x364(%a2),%a1
	btst	#6,0x62(%a3)
	jeq	1f
	exg	%a1,%a2
1:	jsr	(%a0)				| what he is up to
	clr.l	0x4e(%a3)
	move.w	(%a3),%d2
	move.w	0x14(%a3),%d3
	cmp.w	0x1c(%a3),%d2
	jne	1f
	cmp.w	0x20(%a3),%d3
	jeq	2f
1:	jbsr	h_move
2:	move.w	%d7,%d0
	add.w	%d0,%d0
	sub.w	%d0,0x32(%a3)
	jpl	.Lpend
	clr.w	0x32(%a3)
.Lpend:	move.w	0x32(%a3),0x30(%a3)
	lea	0x80(%a3),%a3
	cmp.w	#15,-0x2e(%a3)
	jlt	.Lp1
	rts
.Lnear:	move.w	%d4,%d6				| close in y; close in x as well?
	lsl.w	#6,%d6
	lea	0x304a.w,%a2
	add.w	%d6,%a2
	btst	#2,0x62(%a2)
	jne	8f
	btst	#5,0x63(%a2)
	jne	8f
	cmp.w	#0xb,0x52(%a2)
	jgt	8f
	move.w	(%a2),%d6
	btst	#7,0x42ec.w
	jeq	1f
	move.w	0x14(%a2),%d6
1:	sub.w	%d2,%d6
	add.w	#16,%d6
	cmp.w	#32,%d6
	jhi	8f
	jsr	rom0+0x13a1a
8:	lea	0x384a.w,%a2
	rts
| ---- 15ec0: build the picture of one game frame
	.globl	h_frame
h_frame: movem.l %d0-%d7/%a0-%a6,-(%sp)
	jbsr	match_view
	tst.l	%d0
	jne	1f
	movem.l	(%sp)+,%d0-%d7/%a0-%a6
	movem.l	%d0-%d7/%a0-%a6,-(%sp)
	jmp	rom0+0x15ec4			| not the rink view
1:					| the last picture need not be on screen yet: match_frame waits where it matters
	move.w	#0x38b4,%a5
	move.w	#0x4018,%a6
	moveq	#1,%d6
	jsr	rom0+0x16648			| players' markers
	jsr	rom0+0x162fe			| clock
	jsr	rom0+0x15ff0			| face-off and penalty panel
	jsr	rom0+0xf6ebe
	move.l	%a5,qend
	jbsr	match_frame
	move.l	#0x38b4,0x3d14.w
	bset	#0,0x3f78.w
#ifndef DET
	jbsr	c_now
	tst.l	%d0
	jeq	2f
	bclr	#0,0x3f78.w
	jeq	2f
	jsr	rom0+0x15e6e
2:
#endif
#ifdef DET
	moveq	#1,%d2
3:	move.w	%sr,-(%sp)
	move.w	#0x2200,%sr
	bset	#2,0x3f78.w
	addq.l	#1,detn
	clr.w	-(%sp)
	pea	4f(%pc)
	move.w	%sr,-(%sp)
	jmp	rom0+0x15d9a
4:	bclr	#2,0x3f78.w
	move.w	(%sp)+,%sr
	dbra	%d2,3b
#endif
	movem.l	(%sp)+,%d0-%d7/%a0-%a6
	rts

	.bss
	.even
lastpc:	.long	0
stkret:	.long	0
	.globl	cacrv
cacrv:	.long	0
	.globl	lastpc,vsteps,qend,rendering,occ,occT
occ:	.space	128
occT:	.space	128
vsteps:	.long	0
qend:	.long	0
rendering: .word 0
	.globl tri,tring
	.even
tri: .long 0
tring: .space 256
	.space	4096
host_stack_end: .long 0

#ifdef BENCH
	.text
	.globl bench1,bench2,bench3,bench4
bench1: move.w	#19999,%d0		| 20000 x 6 cycles
1:	dbra	%d0,1b
	rts
bench2:	move.w	#4999,%d0		| 5000 long reads from chip memory
	lea	0x100000,%a0
1:	move.l	(%a0),%d1
	move.l	(%a0),%d1
	dbra	%d0,1b
	rts
bench3:	move.w	#4,%d0			| 10000 nops, never in the cache
1:	.rept 2000
	nop
	.endr
	subq.w	#1,%d0
	jpl	1b
	rts
bench4:	move.w	#4999,%d0
	lea	0x100000,%a0
1:	move.l	%d1,(%a0)
	move.l	%d1,(%a0)
	dbra	%d0,1b
	rts
#endif
