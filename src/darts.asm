; Balloon Fight Darts - new code in $8000-$BFFF (upper NROM-256 half added by the hack)
;
; Demo rules: Player 1 throws a dart with B (B no longer flaps in Balloon Fight mode).
; One dart on screen. It flies sideways in the facing direction, sinks 1 px every 8 frames,
; and stops at platforms, the water or the screen edge. It only hits enemies that are flying
; (2 balloons): the game's own pop routine runs, so the enemy parachutes and still has to be kicked.
; Balloon Trip, bonus phases, the attract demo and Player 2 keep the original controls.

DART_ACT  = $0640   ; 0 = no dart
DART_X    = $0641
DART_Y    = $0642
DART_DIR  = $0643   ; 0 = left, 1 = right (same as object direction $0448)
DART_T    = $0644   ; frames since thrown
DART_SAVY = $0645   ; P1 Y saved while the pop routine runs
DART_VIC  = $0646   ; enemy slot being hit
DART_NEW  = $0647   ; newly pressed buttons this frame
DART_CX   = $0648   ; dart centre X
DART_CY   = $0649   ; dart centre Y
DART_PREV = $064A   ; P1 held buttons last time we looked (the pause check polls the pad first)

DART_TILE  = $E5    ; blank tile in sprite pattern table, filled by tools/chr_dart.py
DART_OAM   = $0204  ; sprite slot 1, unused during Balloon Fight play
DART_SPEED = 3

; ---- replaces "jsr _func_e76a / lda $061c,x / sta $31,x" at $E6FC (X = player) ----
dart_input:
  jsr _func_e76a                 ; poll pad X
  lda a:_var_061c_indexed,X      ; held buttons
  cpx #$00
  bne @store                     ; Player 2: unchanged
  ldy z:$16
  bne @store                     ; Balloon Trip: unchanged
  ldy z:$C8
  bne @store                     ; bonus phase: unchanged
  and #$BF                       ; B no longer flaps (throwing is checked every frame in dart_frame)
@store:
  sta z:_var_0031_indexed,X
  rts

dart_spawn:
  lda #$01
  sta DART_ACT
  lda #$00
  sta DART_T
  lda $0448                      ; P1 facing
  sta DART_DIR
  lda z:$9A                      ; P1 Y
  clc
  adc #$0A
  sta DART_Y
  lda z:$91                      ; P1 X
  ldy DART_DIR
  beq @left
  clc
  adc #$0E
  bcs @off
  sta DART_X
  rts
@left:
  sec
  sbc #$06
  bcc @off
  sta DART_X
  rts
@off:
  lda #$00
  sta DART_ACT
  rts

; ---- replaces "jsr _func_c716" at $F2A2 (start of each normal phase) ----
dart_phase_start:
  lda #$00
  sta DART_ACT
  lda #$F8
  sta DART_OAM
  jmp _func_c716

; ---- replaces "jsr _func_cb74" at $F2DD (Balloon Fight main loop, once per frame) ----
dart_frame:
  jsr _func_cb74                 ; flippers, as before
  ; B newly pressed this frame? ($061C is refreshed every frame by the pause check)
  lda DART_PREV
  eor #$FF
  and $061C
  sta DART_NEW
  lda $061C
  sta DART_PREV
  lda z:$3A                      ; attract demo: no throwing
  bne @nofire
  lda DART_NEW
  and #$40
  beq @nofire
  lda DART_ACT
  bne @nofire                    ; one dart at a time
  lda z:$88                      ; P1 balloons
  beq @nofire
  bmi @nofire
  jsr dart_spawn
@nofire:
  lda DART_ACT
  bne @move
  jmp dart_hide
@move:
  lda DART_DIR
  beq @goleft
  lda DART_X
  clc
  adc #DART_SPEED
  bcs @kill
  cmp #$F8
  bcs @kill
  sta DART_X
  jmp @sink
@goleft:
  lda DART_X
  sec
  sbc #DART_SPEED
  bcc @kill
  sta DART_X
@sink:
  inc DART_T
  lda DART_T
  and #$07
  bne @centre
  inc DART_Y
@centre:
  lda DART_Y
  cmp #$D0                       ; water
  bcs @kill
  clc
  adc #$04
  sta DART_CY
  lda DART_X
  clc
  adc #$04
  sta DART_CX
  jsr dart_hit_platform
  bcs @kill
  jsr dart_hit_enemy
  bcs @kill
  jmp dart_draw
@kill:
  lda #$00
  sta DART_ACT
  jmp dart_hide

; carry set = dart centre is inside a platform box
dart_hit_platform:
  ldy z:$CD                      ; platform count (zero-based), $FF = none
  bmi @none
@loop:
  lda DART_CX
  cmp ($23),Y                    ; left
  bcc @next
  lda ($25),Y                    ; right
  cmp DART_CX
  bcc @next
  lda DART_CY
  cmp ($27),Y                    ; top
  bcc @next
  lda ($29),Y                    ; bottom
  cmp DART_CY
  bcc @next
  sec
  rts
@next:
  dey
  bpl @loop
@none:
  clc
  rts

; carry set = a flying enemy was hit (its balloon is popped by the game's own routine)
dart_hit_enemy:
  ldx #$07
@loop:
  lda z:$88,X
  cmp #$02                       ; flying enemies only
  bne @next
  lda $0475,X                    ; recently hit
  bne @next
  lda DART_CX
  sec
  sbc z:$91,X
  cmp #$10
  bcs @next
  lda DART_CY
  sec
  sbc z:$9A,X
  cmp #$18
  bcs @next
  lda z:$9A,X
  cmp #$08
  bcc @next
  ; pop: victim X, attacker Y = P1, with P1 placed just above the enemy for the height test
  stx DART_VIC
  lda z:$9A
  sta DART_SAVY
  lda z:$9A,X
  sec
  sbc #$08
  sta z:$9A
  lda #$01
  sta z:$4B
  ldy #$00
  jsr _func_ef37
  lda DART_SAVY
  sta z:$9A
  ldx DART_VIC
  sec
  rts
@next:
  dex
  cpx #$02
  bcs @loop
  clc
  rts

dart_draw:
  lda DART_Y
  sta DART_OAM
  lda #DART_TILE
  sta DART_OAM+1
  lda DART_DIR
  bne @right
  lda #$40                       ; flip to point left, palette 0
  bne @attr
@right:
  lda #$00
@attr:
  sta DART_OAM+2
  lda DART_X
  sta DART_OAM+3
  rts

dart_hide:
  lda #$F8
  sta DART_OAM
  rts
