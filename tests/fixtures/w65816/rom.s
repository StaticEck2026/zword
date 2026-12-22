; A two-bank LoROM image in the layout of a Super Nintendo cartridge,
; written for zword's tests. Nothing here comes from an existing program.
; build.py assembles it and fills in the header's checksum.

.p816
.smart -

.segment "CODE"

reset:
        sei
        clc
        xce
        rep #$38
.a16
.i16
        ldx #$1fff
        txs
        lda #$0000
        tcd
        phk
        plb
        jsr clear
        jsl scale
main:
        lda a:mode
        and #$0003
        asl a
        tax
        jsr (handlers,x)
        jsr below
        bcs main
        jsr narrow
        bra main

; Clears the words at $0100-$01fe.
clear:
        ldx #$0000
@loop:
        stz a:$0100,x
        inx
        inx
        cpx #$0100
        bne @loop
        rts

; Called through the table at `handlers`.
handler0:
        lda #$1234
        sta a:$0200
        rts
handler1:
        sep #$20
.a8
        lda #$12
        sta a:$0202
        rep #$20
.a16
        rts
handler2:
        lda #$0010
        jmp shared

handlers:
        .word handler0, handler1, handler2, handler0

; Tail of handler2.
shared:
        clc
        adc a:$0200
        sta a:$0200
        rts

; Carry set when A is below ten.
below:
        cmp #$000a
        bcc @yes
        clc
        rts
@yes:
        sec
        rts

; Works in 8 bits and gives the caller its own widths back.
narrow:
        php
        sep #$30
.a8
.i8
        ldy #$07
        lda #$00
@sum:
        clc
        adc a:$0100,y
        dey
        bpl @sum
        sta a:$0203
        plp
.a16
.i16
        rts

vblank:
        rep #$30
        pha
        inc a:$0210
        pla
        rti

unused:
        rti

mode:   .word $0000

.segment "HEADER"
        .byte "ZWORD TEST ROM       "
        .byte $20               ; LoROM
        .byte $00               ; ROM only
        .byte $06               ; 64 KiB
        .byte $00               ; no RAM
        .byte $01               ; region
        .byte $00
        .byte $00               ; revision
        .word $ffff, $0000      ; complement, checksum
        .word $ffff, $ffff
        .word unused, unused, unused, vblank, $ffff, unused
        .word $ffff, $ffff
        .word unused, $ffff, unused, unused, reset, unused

.segment "FAR"

; Follows the 24-bit pointer at $10 and stores through a 16-bit one.
scale:
        phb
        lda #$2000
        sta $10
        sep #$20
.a8
        lda #$7e
        sta $12
        pha
        plb
        rep #$20
.a16
        ldy #$0004
        lda [$10],y
        asl a
        sta ($10),y
        plb
        rtl
