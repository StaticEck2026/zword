| NHL '94 for the Amiga 1200: start-up, interrupts and the calls the game logic makes into the native engine
	.text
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
irq_l3:
	btst	#5,0xdff01f
	jne	1f
	rte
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
	HK	h_fade,c_fade
	HK	h_palnow,c_palnow
	HK	h_sramw,c_sramw
	HK	h_sramr,c_sramr
	HK	h_sndtick,c_sndtick
	HK	h_sndstop,c_sndstop
	HK	h_tunestop,c_tunestop
	HK	h_sndplay,c_sndplay
	HK	h_quiet,c_quiet
	HK	h_crowd,c_crowd
	HK	h_scroll,c_scroll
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
	moveq	#7,%d4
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
	or.w	%d1,(%a1,%d6.l)
	lsr.l	#8,%d0
	moveq	#0,%d1
	move.b	%d0,%d1
	lsl.w	%d7,%d1
	or.w	%d1,(%a1,%d5.l*2)
	lsr.w	#8,%d0
	move.w	%d0,%d1
	lsl.w	%d7,%d1
	or.w	%d1,(%a1,%d5.l)
	swap	%d0
	lsl.w	%d7,%d0
	or.w	%d0,(%a1)
3:	add.l	%a4,%a1
	add.l	%a4,%a2
	dbra	%d4,1b
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts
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
	moveq	#7,%d4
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
	or.w	%d1,8(%a1,%d6.l)
	lsr.l	#8,%d0
	moveq	#0,%d1
	move.b	%d0,%d1
	lsl.w	%d7,%d1
	or.w	%d1,(%a1,%d6.l)
	lsr.w	#8,%d0
	move.w	%d0,%d1
	lsl.w	%d7,%d1
	or.w	%d1,8(%a1)
	swap	%d0
	lsl.w	%d7,%d0
	or.w	%d0,(%a1)
3:	lea	16(%a1),%a1
	addq.l	#8,%a2
	dbra	%d4,1b
	movem.l	(%sp)+,%d2-%d7/%a2-%a4
	rts
	.endm
	TC	tcomp 0
	TC	tcompf 1
	TS	tcomps 0
	TS	tcompsf 1
| ---- drawing lists. Three short loops, each small enough to run from the processor's 256-byte cache.
| Ent: w 8.b h 11.b xo 12 yo 14 pw 20 W2 22 mko 24, picture at 32
| Rec: im 0 d 4 ent 8 sh 12 wd 14 h 16 T 18.b over 19.b x 20 y 22 pw 24 lw 26 tov 28 (40 long): id 32 xw 34
	.globl	blit_run
blit_run: movem.l %d2-%d3/%a2-%a3,-(%sp)		| run the lists, one blit straight after the other, from the cache
	move.l	20(%sp),%a2
	lea	0xdff040,%a1
	lea	0xdff002,%a3
	jra	3f
	.balign	4
1:	move.l	(%a2)+,%d1
	move.b	(%a0),%d2
	cmp.b	#1,%d2
	jeq	5f
	cmp.l	#tq,%a0
	jcs	2f
	cmp.l	#tq+4*64*36,%a0
	jcs	7f
2:	btst	#6,(%a3)
	jne	2b
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,(%a1)+
	move.l	(%a0)+,8(%a1)
	move.l	(%a0)+,12(%a1)
	move.l	(%a0)+,4(%a1)
	lea	-24(%a1),%a1
	cmp.l	%d1,%a0
	jne	2b
3:	move.l	(%a2)+,%d0
	move.l	%d0,%a0
	jne	1b
	movem.l	(%sp)+,%d2-%d3/%a2-%a3
	rts
5:	btst	#6,(%a3)			| clears: address, modulo, size
	jne	5b
	move.l	#0x1000000,(%a1)
	add.w	#20,%a0
6:	btst	#6,(%a3)
	jne	6b
	move.l	(%a0),0x14(%a1)
	move.w	10(%a0),0x26(%a1)
	move.l	12(%a0),0x1c(%a1)
	add.w	#36,%a0
	move.l	%a0,%d0
	sub.l	%d1,%d0
	jmi	6b
	jra	3b
7:	btst	#6,(%a3)			| copies from the clean plane
	jne	7b
	move.l	#0x9f00000,(%a1)
	moveq	#-1,%d0
	move.l	%d0,4(%a1)
	add.w	#16,%a0
8:	btst	#6,(%a3)
	jne	8b
	move.l	(%a0),0x10(%a1)
	move.l	4(%a0),0x14(%a1)
	move.l	12(%a0),0x24(%a1)
	move.l	16(%a0),0x1c(%a1)
	add.w	#36,%a0
	move.l	%a0,%d0
	sub.l	%d1,%d0
	jmi	8b
	jra	3b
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
	.globl	asm_clip,asm_blits,asm_shared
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

asm_blits: movem.l %d2-%d7/%a2-%a4,-(%sp)		| (count, erase list): one blit each, and the note of what to erase
	move.l	40(%sp),%d7
	move.l	44(%sp),%a2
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
	jra	.Lbs

asm_shared: movem.l %d2-%d7/%a2-%a6,-(%sp)		| (count, erase list, buffer, camera y:x): the plane shared by rink and players
	move.l	48(%sp),%d7
	move.l	52(%sp),%a2
	lea	recs,%a0
	move.l	bq,%a1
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
	move.l	%d2,(%a1)+
	moveq	#-1,%d2
	move.w	%d3,%d4
	add.w	%d4,%d4
	cmp.w	%d5,%d4
	jls	6f
	clr.w	%d2
6:	move.l	%d2,(%a1)+
	move.l	%d1,(%a1)+
	addq.l	#4,%a1
	move.l	(%a0),%d0
	add.l	24(%a3),%d0
	cmp.b	#8,10(%a3)			| sprite layout: outline of 8 bytes a row
	jne	8f
	moveq	#0,%d2
	move.b	31(%a0),%d2
	lsl.w	#3,%d2
	sub.l	%d2,%d0
	moveq	#2,%d5
8:	move.l	%d0,(%a1)+
	move.l	%d1,(%a1)+
	moveq	#64,%d2
	sub.w	%d4,%d2
	move.w	%d2,(%a1)+
	addq.l	#2,%a1
	lsl.w	#2,%d5
	sub.w	%d4,%d5
	move.w	%d5,(%a1)+
	move.w	%d2,(%a1)+
	move.w	16(%a0),(%a1)+
	move.w	%d3,(%a1)+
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
.Lse:	move.l	%a1,bq
	move.l	%a2,%d0
	sub.l	52(%sp),%d0
	divu.w	#36,%d0
	ext.l	%d0
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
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
1:	btst	#0,0x3f78.w		| the last picture must be on screen first
	jne	1b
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
