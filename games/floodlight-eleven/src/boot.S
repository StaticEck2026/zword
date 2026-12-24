| Floodlight Eleven: vectors, cartridge header, start-up
	.section .vectors,"a"
	.long	0x00FFFE00, _start
	.rept	26
	.long	_fault
	.endr
	.long	_hint, _fault, _vint, _fault
	.rept	32
	.long	_fault
	.endr
	.ascii	"SEGA MEGA DRIVE "
	.ascii	"(C)HOMEBREW 2026"
	.ascii	"FLOODLIGHT ELEVEN                               "
	.ascii	"FLOODLIGHT ELEVEN                               "
	.ascii	"GM 00000011-00"
	.word	0
	.ascii	"J               "
	.long	0, _romend-1, 0xFF0000, 0xFFFFFF
	.ascii	"            "
	.ascii	"            "
	.ascii	"                                        "
	.ascii	"JUE             "
	.text
	.globl	_start
_start:
	move.w	#0x2700,%sr
	move.b	0xA10001,%d0
	andi.b	#15,%d0
	beq.s	1f
	move.l	#0x53454741,0xA14000
1:	tst.w	0xC00004
	move.w	#0x100,0xA11100		| hold the Z80: the 68000 drives the sound chips itself
	move.w	#0x100,0xA11200
	lea	0xFF0000,%a0
	move.w	#0x3F7F,%d0
	moveq	#0,%d1
2:	move.l	%d1,(%a0)+
	dbra	%d0,2b
	lea	_data_rom,%a0
	lea	_data,%a1
	move.l	#_edata,%d0
3:	cmp.l	%a1,%d0
	bls.s	4f
	move.w	(%a0)+,(%a1)+
	bra.s	3b
4:	lea	0x00FFFE00,%sp
	jsr	main
5:	bra.s	5b
_fault:	movem.l	%d0-%a7,0xFFFFFE20
	move.l	10(%sp),0xFFFFFE08
	move.w	%sr,0xFFFFFE00		| left for the tests to find
	move.l	2(%sp),0xFFFFFE04
	move.w	#0xFA17,0xFFFFFE02
6:	bra.s	6b
_hint:	rte
_vint:	movem.l	%d0-%d1/%a0-%a1,-(%sp)
	jsr	vblank
	movem.l	(%sp)+,%d0-%d1/%a0-%a1
	rte
	.globl	memcpy, memset, __mulsi3, __divsi3, __modsi3, __udivsi3, __umodsi3
memcpy:	movem.l	4(%sp),%a0-%a1
	move.l	12(%sp),%d0
	move.l	%a0,%d1
	bra.s	2f
1:	move.b	(%a1)+,(%a0)+
2:	subq.l	#1,%d0
	bcc.s	1b
	move.l	%d1,%d0
	move.l	%d1,%a0
	rts
memset:	move.l	4(%sp),%a0
	move.l	8(%sp),%d1
	move.l	12(%sp),%d0
	bra.s	2f
1:	move.b	%d1,(%a0)+
2:	subq.l	#1,%d0
	bcc.s	1b
	move.l	4(%sp),%d0
	move.l	%d0,%a0
	rts
__mulsi3:
	move.w	4(%sp),%d0
	mulu.w	10(%sp),%d0
	move.w	6(%sp),%d1
	mulu.w	8(%sp),%d1
	add.w	%d1,%d0
	swap	%d0
	clr.w	%d0
	move.w	6(%sp),%d1
	mulu.w	10(%sp),%d1
	add.l	%d1,%d0
	rts
udiv:	| d0 / d1 -> d0, rest d1
	movem.l	%d2-%d4,-(%sp)
	moveq	#0,%d2
	moveq	#31,%d3
1:	add.l	%d0,%d0
	addx.l	%d2,%d2
	cmp.l	%d1,%d2
	bcs.s	2f
	sub.l	%d1,%d2
	addq.w	#1,%d0
2:	dbra	%d3,1b
	move.l	%d2,%d1
	movem.l	(%sp)+,%d2-%d4
	rts
__udivsi3: movem.l 4(%sp),%d0-%d1
	bra.s	udiv
__umodsi3: movem.l 4(%sp),%d0-%d1
	bsr.s	udiv
	move.l	%d1,%d0
	rts
__divsi3: movem.l 4(%sp),%d0-%d1
	tst.l	%d0
	bpl.s	1f
	neg.l	%d0
1:	tst.l	%d1
	bpl.s	2f
	neg.l	%d1
2:	bsr.s	udiv
	move.b	4(%sp),%d1
	eor.b	%d1,8(%sp)
	bpl.s	3f
	neg.l	%d0
3:	rts
__modsi3: movem.l 4(%sp),%d0-%d1
	tst.l	%d0
	bpl.s	1f
	neg.l	%d0
1:	tst.l	%d1
	bpl.s	2f
	neg.l	%d1
2:	bsr.s	udiv
	move.l	%d1,%d0
	tst.b	4(%sp)
	bpl.s	3f
	neg.l	%d0
3:	rts
	.section .rodata
	.macro	bin name, file
	.globl	\name
	.balign	4
\name:	.incbin	"\file"
	.endm
	bin	ground_t, "ground_t.bin"
	bin	ground_m, "ground_m.bin"
	bin	title_t, "title_t.bin"
	bin	title_m, "title_m.bin"
	bin	font_t, "font.bin"
	bin	small_t, "small.bin"
	bin	players_t, "players.bin"
