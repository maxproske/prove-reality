; A proof about the fixed rules, checked twice on a 6507.
; All register and memory addresses in the computation are explicit.
; No subroutines, stack, timer, interrupts or player input are needed.
vsync = $00
vblank = $01
wsync = $02
colupf = $08
colubk = $09
pf0 = $0d
pf1 = $0e
pf2 = $0f

old = $80
col = $b0
speed = $e0
lost = $e1
before = $e2
rev = $e3
gain = $e4
phase = $e5
clutch = $e7
turn = $e8
gear = $e9
best = $ea
next = $eb
lo = $f0
hi = $f1
winlo = $f2
winhi = $f3
result = $f4

reset:
    sei
    cld
    ldx #$ff
    txs
    lda #2
    sta vblank
    lda #0
    sta vsync
    ldx #$29
clear_tia:
    sta 0,x
    dex
    cpx #3
    bne clear_tia
    ldx #$7f
clear_ram:
    sta old,x
    dex
    bpl clear_ram

; The other six limits are the proposed certificate. Check the
; four constants established directly by the proof of Base.
    lda caps
    bne bad_base
    lda caps+1
    cmp #32
    bne bad_base
    lda caps+2
    cmp #64
    bne bad_base
    lda caps+9
    cmp #253
    beq parity
bad_base:
    jmp reject

; Even columns, then odd columns. At speed zero or one there
; is no predecessor by acceleration.
parity:
    ldx #47
    lda #0
clear_old:
    sta old,x
    dex
    bpl clear_old
column:
    lda speed
    sec
    sbc #2
    sta before
    lda #3
    sta lost
    ldx #0
cell:
    lda #0
    sta gain
    ldy prev,x
    lda old,y
    beq pause
    sta rev
    cpx #8
    bcs fourth
    txa
    and #3
    jmp bump
fourth:
    txa
    and #7
bump:
    beq bumped
    dec rev
bumped:
    ldy rev
    cpy #32
    bcc legal
    dey
legal:
    cpx #8
    bcs top_four
    lda top3,y
    jmp margin
top_four:
    lda top4,y
margin:
    sec
    sbc before
    bcc pause
    beq pause
    cmp #16
    tya
    bcs store_gain
    adc #1
store_gain:
    sta gain

; Free tach on entering third, and on entry to fourth if k >= 5.
pause:
    lda speed
    cmp #65
    bcc full
    ldy lost
    cpy #3
    beq empty
    cpy #5
    bcc ceiling
    cmp #128
    bcc full
ceiling:
    lda caps-1,y
    cmp speed
    bcc empty
    ldy prev,x
    lda col-8,y
    clc
    adc #3
    cmp #32
    bcs full
    sta rev
    lda speed
    lsr
    lsr
    lsr
    clc
    adc #1
    cmp rev
    bcs maximum
    lda rev
    jmp maximum
full:
    lda #32
    jmp maximum
empty:
    lda #0
maximum:
    cmp gain
    bcs save
    lda gain
save:
    sta col,x
    cmp #0
    beq allowed
    ldy lost
    lda caps,y
    cmp speed
    bcs allowed
    jmp reject
allowed:
    inx
    txa
    and #7
    bne again
    inc lost
    cpx #48
    beq complete
again:
    jmp cell
complete:
    ldx #47
copy:
    lda col,x
    sta old,x
    dex
    bpl copy
    lda speed
    clc
    adc #2
    cmp #254
    bcs end_parity
    sta speed
    jmp column
end_parity:
    cmp #255
    beq envelope
    lda #1
    sta speed
    jmp parity

; Bound the sum from turn zero through turn 165. Clamp
; 2*(turn-k) to a byte before taking the smaller limit.
envelope:
    ldx #9
    lda #0
    sta best
row:
    stx lost
    lda turn
    sec
    sbc lost
    bcc skip
    asl
    bcs use_cap
    cmp caps,x
    bcc use_cost
use_cap:
    lda caps,x
use_cost:
    cmp best
    bcc skip
    sta best
skip:
    dex
    bpl row
tally:
    lda best
    clc
    adc lo
    sta lo
    lda hi
    adc #0
    sta hi
    inc turn
    lda turn
    cmp #166
    bne envelope
    lda hi
    cmp #$61
    bcc route
    jmp reject

; Check one fixed short witness. Entering turn zero, frame 6,
; tach 9, clutch down, in neutral. Gas stays on through turn 144.
route:
    lda #0
    sta speed
    sta turn
    lda #1
    sta clutch
    lda #6
    sta phase
    lda #9
    sta rev
witness:
    lda winlo
    clc
    adc speed
    sta winlo
    lda winhi
    adc #0
    sta winhi
    inc phase
    lda phase
    and #7
    sta phase
    lda turn
    cmp #144
    bcs pressed
    ldx next
    cpx #7
    bcs released
    cmp pulls,x
    bne released
    inc next
pressed:
    lda #1
    jmp sample
released:
    lda #0
sample:
    ldx clutch
    sta clutch
    cpx #0
    beq engaged
    cmp #0
    bne free
    ldx gear
    cpx #4
    bcs free
    inc gear
free:
    lda turn
    cmp #145
    bcs idle
    lda rev
    clc
    adc #3
    cmp #32
    bcs reject
    sta rev
    jmp next_turn
idle:
    lda rev
    sec
    sbc #3
    bcs coast
    lda #0
coast:
    sta rev
    jmp next_turn
engaged:
    ldx gear
    beq free
    lda phase
    and masks,x
    bne hold
    inc rev
    lda rev
    cmp #32
    bcs reject
hold:
    ldy rev
    cpx #4
    bne other
    lda top4,y
    jmp pull
other:
    cpx #3
    bne low
    lda top3,y
    jmp pull
low:
    tya
    cpx #2
    bne pull
    cmp #20
    adc rev
pull:
    sec
    sbc speed
    beq next_turn
    bcs accelerate
    dec speed
    jmp next_turn
accelerate:
    inc speed
    inc speed
    cmp #16
    bcc next_turn
    dec rev
next_turn:
    inc turn
    lda turn
    cmp #167
    beq finished
    jmp witness
finished:
    lda winhi
    cmp #$61
    bcc reject
    lda #1
    sta result
    jmp report
reject:
    lda #0
    sta result
    jmp report

caps:
    .data caps
prev:
    .data prev
top3:
    .data top3
top4:
    .data top4
masks:
    .data masks
pulls:
    .data pulls
end_check:

.org $fb00
; Colour the verdict. Print the exact distances only when the
; measured pair matches the printed numbers. A different valid
; certificate or win has its own screen.
first = $f5
limit = $f6
report:
    ldx #96
    lda result
    beq select_page
    ldx #48
    lda lo
    cmp #$f0
    bne select_page
    lda hi
    cmp #$60
    bne select_page
    lda winlo
    cmp #$16
    bne select_page
    lda winhi
    cmp #$61
    bne select_page
    ldx #0
select_page:
    stx first
    txa
    clc
    adc #48
    sta limit
    lda #$a0
    sta colubk
frame:
    lda #2
    sta wsync
    sta vsync
    sta wsync
    sta wsync
    sta wsync
    lda #0
    sta vsync
    ldx #36
top:
    sta wsync
    dex
    bne top
    ldx first
    ldy #4
    lda #0
    sta wsync
    sta vblank
    jmp draw
again_line:
    sta wsync
draw:
    lda ink,x
    sta colupf
    lda left0,x
    sta pf0
    lda left1,x
    sta pf1
    lda left2,x
    sta pf2
    lda right0,x
    sta pf0
    lda right1,x
    nop
    sta pf1
    lda right2,x
    nop
    sta pf2
    dey
    bne again_line
    ldy #4
    inx
    cpx limit
    bne again_line
    lda #2
    sta wsync
    sta vblank
    ldx #29
overscan:
    sta wsync
    dex
    bne overscan
    jmp frame

.org $fc00
ink:
    .data ink
left0:
    .data left0
left1:
    .data left1
left2:
    .data left2
right0:
    .data right0
right1:
    .data right1
right2:
    .data right2
end_screen:
