; Balloon Fight Darts v1.0 - new code in $8000-$BFFF (upper NROM-256 half added by the hack)
;
; Rules
;   B throws a dart in Balloon Fight (1 or 2 players); B no longer flaps there, A still does.
;   Each player has one dart on screen. It flies the way you face and sinks slowly.
;   Darts stop at platforms, the water and the screen edge.
;   A player's dart pops a flying enemy's balloon with the game's own pop code (normal points),
;   so the enemy parachutes and still has to be kicked. In 2P it can pop the other player too.
;   Green and yellow enemies throw darts back after flashing; pink enemies never do.
;   An enemy dart costs a player one balloon, like being bumped.
;   Balloon Trip is unchanged. In bonus stages B does nothing.
;
; Dart slots: 0 = P1, 1 = P2, 2-3 = enemy darts.

D_ACT   = $0640   ; [4] 0 = free
D_X     = $0644   ; [4]
D_Y     = $0648   ; [4]
D_DIR   = $064C   ; [4] 0 = left, 1 = right
D_T     = $0650   ; [4] frames alive
D_OWN   = $0654   ; [4] object that threw it
E_COOL  = $0658   ; [8] per object (2-7 used): frames until an enemy may wind up
E_WIND  = $0660   ; [8] per object: wind-up frames left (enemy flashes), 0 = none
P_PREV  = $0668   ; [2] held buttons last frame
T_NEW   = $066A
T_CX    = $066B
T_CY    = $066C
T_SAVY  = $066D   ; attacker Y saved around the pop call
T_SAVB  = $066E   ; attacker balloons saved around the pop call
T_VIC   = $066F
T_SLOT  = $0670
T_OBJ   = $0671
T_SPD   = $0672

DART_TILE = $E5   ; blank sprite tile filled by tools/chr_dart.py

; ---------------------------------------------------------------------------
; Title screen: the original title data ($D930) plus "WITH DARTS" under the logo (row 16)
title_list:
  .word $D930, title_extra, $0000
title_extra:
  .byte $22, $0B, 10
  .byte $20, $12, $1D, $11, $24, $0D, $0A, $1B, $1D, $1C   ; W I T H _ D A R T S
  .byte $00

; ---------------------------------------------------------------------------
; Tables
dart_oam_lo:    .byte $04, $00, $08, $0C        ; OAM byte offset per dart slot
dart_speed:     .byte 3, 3, 2, 2                ; enemy darts are slower, so they can be dodged
dart_attr:      .byte $00, $01, $03, $03        ; P1 palette 0, P2 palette 1, enemies palette 3
; object OAM bases, same tables as the game ($E392 / $E39B), chosen by frame parity
obj_oam_a:      .byte $20,$38,$50,$68,$80,$98,$B0,$C8,$08
obj_oam_b:      .byte $20,$38,$C8,$B0,$98,$80,$68,$50,$08
; enemy behaviour by type: 0 pink, 1 green, 2 yellow
en_cool_base:   .byte $00, 150, 90
en_wind:        .byte $00, 30, 20

; ---------------------------------------------------------------------------
; replaces "jsr _func_e76a / lda $061c,x / sta $31,x" at $E6FC (X = player 0/1)
dart_input:
  jsr _func_e76a                 ; poll pad X
  lda a:_var_061c_indexed,X      ; held buttons
  ldy z:$16
  bne @store                     ; Balloon Trip: unchanged
  and #$BF                       ; B never flaps in Balloon Fight (throwing is in dart_frame)
@store:
  sta z:_var_0031_indexed,X
  rts

; ---------------------------------------------------------------------------
; replaces "jsr _func_c716" at $F2A2 (start of each normal phase)
dart_phase_start:
  ldx #$03
@d:
  lda #$00
  sta D_ACT,X
  dex
  bpl @d
  jsr dart_hide_all
  ldx #$07
@e:
  lda #$00
  sta E_WIND,X
  txa                            ; stagger first throws: 120 + 16 * slot frames
  asl a
  asl a
  asl a
  asl a
  clc
  adc #120
  sta E_COOL,X
  dex
  bpl @e
  lda #$FF                       ; ignore a B already held when the phase starts
  sta P_PREV
  sta P_PREV+1
  jmp _func_c716

; ---------------------------------------------------------------------------
; replaces "jsr _func_cb74" at $F2DD (Balloon Fight main loop, once per frame, after objects are drawn)
dart_frame:
  jsr _func_cb74                 ; flippers, as before
  jsr dart_any_enemy
  bcs @live
  ldx #$03                       ; phase cleared: no darts frozen on screen during the clear pause
@clr:
  lda #$00
  sta D_ACT,X
  dex
  bpl @clr
  jmp dart_hide_all
@live:
  lda z:$3A                      ; attract demo: players don't throw
  bne @noplayers
  ldx #$00                       ; refresh both pads every frame (the game reads them only every few frames)
  jsr _func_e76a
  ldx #$01
  jsr _func_e76a
  ldx #$00
  jsr dart_player_fire
  ldx #$01
  jsr dart_player_fire
@noplayers:
  jsr dart_enemy_ai
  ldx #$03
@slot:
  stx T_SLOT
  jsr dart_update
  ldx T_SLOT
  jsr dart_draw
  ldx T_SLOT
  dex
  bpl @slot
  rts

; carry set if any enemy is still in play
dart_any_enemy:
  ldx #$07
@l:
  lda z:$88,X
  bpl @yes
  dex
  cpx #$02
  bcs @l
  clc
  rts
@yes:
  sec
  rts

; X = player 0/1: throw on a new B press
dart_player_fire:
  lda P_PREV,X
  eor #$FF
  and $061C,X
  sta T_NEW
  lda $061C,X
  sta P_PREV,X
  lda T_NEW
  and #$40
  beq @no
  lda D_ACT,X
  bne @no                        ; one dart per player
  lda z:$88,X
  beq @no
  bmi @no
  stx T_OBJ
  jsr dart_spawn                 ; slot X, thrower T_OBJ
  lda $F1                        ; throw sound
  ora #$02
  sta $F1
@no:
  rts

; X = dart slot, T_OBJ = thrower object
dart_spawn:
  ldy T_OBJ
  lda #$01
  sta D_ACT,X
  lda #$00
  sta D_T,X
  tya
  sta D_OWN,X
  lda $0448,Y
  sta D_DIR,X
  lda $009A,Y
  clc
  adc #$0A
  sta D_Y,X
  lda $0448,Y
  beq @left
  lda $0091,Y
  clc
  adc #$0E
  bcs @off
  sta D_X,X
  rts
@left:
  lda $0091,Y
  sec
  sbc #$06
  bcc @off
  sta D_X,X
  rts
@off:
  lda #$00
  sta D_ACT,X
  rts

; ---------------------------------------------------------------------------
; Enemy throwing: green and yellow enemies line up, flash, then throw
dart_enemy_ai:
  ldx #$07
@loop:
  stx T_OBJ
  lda z:$88,X
  cmp #$02                       ; flying with a balloon
  bne @reset
  lda $0451,X
  beq @reset                     ; pink: never throws
  cmp #$03
  bcs @reset                     ; anything else (parachuting, pumping, eaten)
  tay                            ; Y = 1 green, 2 yellow
  lda E_WIND,X
  beq @cooling
  ; winding up
  dec E_WIND,X
  bne @next
  jsr dart_enemy_throw
  jmp @next
@cooling:
  lda E_COOL,X
  beq @ready
  dec E_COOL,X
  jmp @next
@ready:
  jsr dart_enemy_lined_up
  bcc @next
  jsr dart_free_enemy_slot
  bcc @next
  ldx T_OBJ
  ldy $0451,X
  lda en_wind,Y
  sta E_WIND,X
  jmp @next
@reset:
  lda #$00
  sta E_WIND,X
@next:
  ldx T_OBJ
  jsr dart_enemy_flash
  ldx T_OBJ
  dex
  cpx #$02
  bcs @loop
  rts

; X = enemy: throw now (if a slot is free) and restart its cooldown
dart_enemy_throw:
  jsr dart_free_enemy_slot       ; returns slot in X, carry set if found
  bcc @cool
  jsr dart_spawn
  lda $F1                        ; throw sound
  ora #$02
  sta $F1
@cool:
  ldx T_OBJ
  ldy $0451,X
  lda z:$19                      ; a little randomness: + (frame & 63)
  and #$3F
  clc
  adc en_cool_base,Y
  sta E_COOL,X
  rts

; carry set and X = free enemy dart slot (2 or 3)
dart_free_enemy_slot:
  ldx #$02
  lda D_ACT,X
  beq @yes
  inx
  lda D_ACT,X
  beq @yes
  clc
  rts
@yes:
  sec
  rts

; X = enemy: carry set if it faces a live player at about its height, not too close
dart_enemy_lined_up:
  ldy #$01
@p:
  lda $0088,Y
  beq @nextp
  bmi @nextp
  lda $00BD,Y                    ; player invincible (just respawned)
  bne @nextp
  lda $009A,Y
  sec
  sbc z:$9A,X
  jsr dart_abs
  cmp #$0C
  bcs @nextp
  lda $0091,Y
  sec
  sbc z:$91,X                    ; player X - enemy X
  bcc @leftside
  cmp #$18                       ; player to the right, at least 24 px away
  bcc @nextp
  lda $0448,X
  bne @yes
  beq @nextp
@leftside:
  jsr dart_abs
  cmp #$18
  bcc @nextp
  lda $0448,X
  beq @yes
@nextp:
  dey
  bpl @p
  clc
  rts
@yes:
  sec
  rts

dart_abs:
  bpl @pos
  eor #$FF
  clc
  adc #$01
@pos:
  rts

; X = enemy: while winding up, flash its sprites (palette swap every 4 frames)
dart_enemy_flash:
  lda E_WIND,X
  beq @done
  lda z:$19
  and #$04
  beq @done
  lda z:$19
  lsr a
  bcs @b
  lda obj_oam_a,X
  jmp @have
@b:
  lda obj_oam_b,X
@have:
  tay
  lda #$06
  sta T_SPD
@spr:
  lda $0202,Y
  eor #$01
  sta $0202,Y
  iny
  iny
  iny
  iny
  dec T_SPD
  bne @spr
@done:
  rts

; ---------------------------------------------------------------------------
; X = dart slot: move, collide
dart_update:
  lda D_ACT,X
  bne @move
  rts
@move:
  lda dart_speed,X
  sta T_SPD
  lda D_DIR,X
  beq @goleft
  lda D_X,X
  clc
  adc T_SPD
  bcs @kill
  cmp #$F8
  bcs @kill
  sta D_X,X
  jmp @sink
@goleft:
  lda D_X,X
  sec
  sbc T_SPD
  bcc @kill
  sta D_X,X
@sink:
  inc D_T,X
  lda D_T,X
  and #$07
  bne @centre
  inc D_Y,X
@centre:
  lda D_Y,X
  cmp #$D0                       ; water
  bcs @kill
  clc
  adc #$04
  sta T_CY
  lda D_X,X
  clc
  adc #$04
  sta T_CX
  jsr dart_hit_platform
  bcs @kill
  ldx T_SLOT
  jsr dart_hit_objects
  bcs @kill
  rts
@kill:
  ldx T_SLOT
  lda #$00
  sta D_ACT,X
  rts

; carry set = dart centre is inside a platform box
dart_hit_platform:
  ldy z:$CD                      ; platform count (zero-based), $FF = none
  bmi @none
@loop:
  lda T_CX
  cmp ($23),Y                    ; left
  bcc @next
  lda ($25),Y                    ; right
  cmp T_CX
  bcc @next
  lda T_CY
  cmp ($27),Y                    ; top
  bcc @next
  lda ($29),Y                    ; bottom
  cmp T_CY
  bcc @next
  sec
  rts
@next:
  dey
  bpl @loop
@none:
  clc
  rts

; X = dart slot. Player darts hit flying enemies and the other player; enemy darts hit players.
; carry set = hit something (dart is used up)
dart_hit_objects:
  cpx #$02
  bcs @enemydart
  ldx #$07                       ; player dart: enemies 7..2, then players 1..0
@pl:
  cpx T_SLOT
  beq @plnext                    ; not yourself
  jsr dart_touch
  bcc @plnext
  cpx #$02
  bcs @isenemy
  lda z:$88,X                    ; player victim: needs balloons
  beq @plnext
  bmi @plnext
  lda z:$BD,X
  bne @plnext                    ; invincible
  jmp @hit
@isenemy:
  lda z:$88,X
  cmp #$02                       ; enemy victim: flying only
  bne @plnext
@hit:
  ldy T_SLOT                     ; attacker = throwing player
  jmp dart_pop
@plnext:
  dex
  bpl @pl
  clc
  rts
@enemydart:
  ldx #$01
@en:
  jsr dart_touch
  bcc @ennext
  lda z:$88,X
  beq @ennext
  bmi @ennext
  lda z:$BD,X
  bne @ennext
  ldy T_SLOT
  lda D_OWN,Y
  tay                            ; attacker = enemy that threw it
  jmp dart_pop
@ennext:
  dex
  bpl @en
  clc
  rts

; X = object: carry set if the dart centre is inside its 16x24 box and it can be hit now
dart_touch:
  lda $0475,X                    ; recently hit
  bne @no
  lda T_CX
  sec
  sbc z:$91,X
  cmp #$10
  bcs @no
  lda T_CY
  sec
  sbc z:$9A,X
  cmp #$18
  bcs @no
  lda z:$9A,X
  cmp #$08
  bcc @no
  sec
  rts
@no:
  clc
  rts

; Pop object X's balloon with the game's own routine $EF37 (victim X, attacker Y).
; The routine wants the attacker above the victim (and an enemy attacker to have its balloon),
; so both are set for the call and put back afterwards. Returns carry set.
dart_pop:
  stx T_VIC
  sty T_OBJ
  lda $009A,Y
  sta T_SAVY
  lda $0088,Y
  sta T_SAVB
  lda z:$9A,X
  sec
  sbc #$08
  sta $009A,Y
  cpy #$02
  bcc @call
  lda #$02
  sta $0088,Y
@call:
  lda #$01
  sta z:$4B
  jsr _func_ef37
  ldy T_OBJ
  lda T_SAVY
  sta $009A,Y
  lda T_SAVB
  sta $0088,Y
  ldx T_VIC
  sec
  rts

; ---------------------------------------------------------------------------
; X = dart slot: write or hide its sprite. Enemy darts share the fish's first two sprites,
; so while the fish is out they flicker with it (every other frame).
dart_draw:
  ldy dart_oam_lo,X
  lda D_ACT,X
  beq @hide
  cpx #$02
  bcc @show
  lda z:$87                      ; fish status: negative = not out
  bmi @show
  lda z:$19
  and #$01
  bne @show
  rts                            ; fish's turn this frame
@show:
  lda D_Y,X
  sta $0200,Y
  lda #DART_TILE
  sta $0201,Y
  lda D_DIR,X
  bne @right
  lda dart_attr,X
  ora #$40                       ; flip to point left
  bne @attr
@right:
  lda dart_attr,X
@attr:
  sta $0202,Y
  lda D_X,X
  sta $0203,Y
  rts
@hide:
  cpx #$02
  bcc @off
  lda z:$87                      ; fish slots: leave them to the fish while it's out
  bpl @done
@off:
  lda #$F8
  sta $0200,Y
@done:
  rts

dart_hide_all:
  lda #$F8
  sta $0200
  sta $0204
  ldy z:$87                      ; fish slots only when the fish isn't using them
  bpl @done
  sta $0208
  sta $020C
@done:
  rts
