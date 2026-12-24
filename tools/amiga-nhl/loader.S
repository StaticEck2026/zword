| AmigaDOS part: reads the game into whatever memory is free, then takes the machine over and puts every page in its place
	.text
	.globl	_start
_start:	movem.l	%d2-%d7/%a2-%a6,-(%sp)
	jbsr	load_files
	tst.l	%d0
	jne	1f
	move.l	4.w,%a6
	lea	super(%pc),%a5
	jsr	-30(%a6)
1:	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	moveq	#20,%d0
	rts
super:	move.w	#0x2700,%sr
	lea	0xdff000,%a0
	move.w	#0x7fff,0x9a(%a0)
	move.w	#0x7fff,0x9c(%a0)
	move.w	#0x7fff,0x96(%a0)
	move.w	#0,0x180(%a0)
#ifdef FLOPPY
	move.b	#0xff,0xbfd100			| the disk motors off: nobody else will do it from here on
	nop
	move.b	#0x87,0xbfd100
	nop
	move.b	#0xff,0xbfd100
#endif
	move.l	mv_mem,%a3
	tst.l	2036(%a3)
	jeq	1f
	.word	0xf4f8				| cpusha bc: write the caches back
	move.l	#0x0000c040,%d0			| chip memory and the chips: never cached
	.word	0x4e7b,0x0006			| movec d0,dtt0
	move.l	#0x00ffc000,%d0			| everything else: write-through
	.word	0x4e7b,0x0007			| movec d0,dtt1
	.word	0x4e7b,0x0005			| movec d0,itt1
1:	moveq	#0,%d0
	movec	%d0,%cacr
	move.l	mv_mem,%a3		| table, then code, then stack, all above the part that is filled
	jmp	2048(%a3)
	.globl	mover,mover_end
mover:	moveq	#0,%d7			| page number
1:	move.l	(%a3,%d7.l*4),%a0	| where page d7 is now
	move.l	%d7,%d0
	lsl.l	#8,%d0
	lsl.l	#4,%d0
	move.l	%d0,%a1			| where it belongs
	cmp.l	%a0,%a1
	beq.s	4f
	move.l	%a0,%d2
	move.w	#1023,%d1
2:	move.l	(%a0),%d3
	move.l	(%a1),(%a0)+
	move.l	%d3,(%a1)+
	dbra	%d1,2b
	move.l	%d7,%d1			| whichever page was lying there has moved
3:	addq.l	#1,%d1
	cmp.l	#PAGES,%d1
	bcc.s	4f
	cmp.l	(%a3,%d1.l*4),%d0
	bne.s	3b
	move.l	%d2,(%a3,%d1.l*4)
4:	addq.l	#1,%d7
	cmp.l	#PAGES,%d7
	bcs.s	1b
	move.l	2040(%a3),%d0
	move.l	2044(%a3),%d1
	jmp	0x2e000
mover_end:
	.globl	oscall
oscall:	movem.l	%d2-%d7/%a2-%a6,-(%sp)
	move.l	48(%sp),%a6
	move.l	52(%sp),%a5
	movem.l	56(%sp),%d0-%d3
	move.l	72(%sp),%a1
	add.l	%a6,%a5
	jsr	(%a5)
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	rts
