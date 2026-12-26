# Ashes of the Board

**A horror-tinged roguelike chess run, written in plain Java with no outside libraries.** You sit in a cellar across from a
masked opponent. Win and you keep the pieces that survived; lose and you keep only your king.

![The title screen](docs/screens/menu.png)

| The board | The card dealer |
|---|---|
| ![A game in progress](docs/screens/board.png) | ![Cards for sale](docs/screens/shop.png) |

All music and sound is synthesised in Java. The boards, cards and effects are drawn in code; the people and painted
backdrops started as AI-generated images.

## How a run works

1. **Shop.** Your surviving pieces are placed for free. Buy more until you meet the level's minimum. Three dealers sell
   cards, sell pieces, and buy either back at half price.
2. **Hand.** Choose up to five cards to take in, and more at higher levels.
3. **Play.** Normal chess rules, without castling. Your army is set up at random on the back rank and the opponent
   mirrors it. Playing a card does not use up your move.
4. **Win** and your survivors go on to the next level. **Draw** and you replay the level with your survivors. **Lose** and
   only the king is left. The run ends when you can no longer afford the level's minimum army.

There are 23 cards. Some help only you, such as bishops that shoot. Others change the rules for both sides, such as
Chrono Shift, which slides every piece except the kings one square to the right every five moves. The opponent plans
with plain chess rules and does not see your cards coming.

The full rules are in [DESIGN.md](DESIGN.md).

## Play

You need a Java development kit, version 17 or later.

On Windows, run `run.cmd`. Anywhere else, from this folder:

```bash
javac -d out *.java
java -cp out RoguelikeChessAppSwing
```

Use the mouse, or the arrow keys and Enter.

## The opponent

The computer player searches ahead with alpha-beta pruning. It gets deeper, slower and more careful as levels rise:
from one move deep with 30% random moves at level 1, to six deep with four seconds a move from level 14.

Do the levels really get harder? I let them play each other: 30 games per pair, plain chess with random mirrored armies,
each setup played from both sides.

| Pair | Higher level's score | Rating gap (Elo), 95% range |
|---|---|---|
| 2 against 1 | 87% | 325 (242 to 455) |
| 3 against 2 | 92% | 417 (286 to 708) |
| 4 against 3 | 97% | 585 (384 to 708) |
| 5 against 4 | 95% | 512 (345 to 708) |
| 6 against 5 | 68% | 134 (37 to 256) |
| 7 against 6 | 62% | 83 (-33 to 221) |
| 8 against 7 | 88% | 352 (229 to 654) |
| 11 against 8 | 80% | 241 (105 to 522) |

Every step up is stronger, except that 6 to 7 is too small to be sure of. The jumps are uneven: levels 2 to 5 climb
steeply, then 5 to 7 are nearly flat. Levels above 11 were not measured, and neither were the cards. The games ran six at
a time on a busy laptop, which can make the deeper levels search less than they would for you. To repeat it:
`java -cp out Arena 15 6` (numbers in [docs/ai_levels.csv](docs/ai_levels.csv)).

## Tests

`test.cmd` compiles the game and runs 234 checks. They include counting every legal move from known positions
against published totals, the cards, the economy, a full run, and the computer player.

## Code

| File | What it does |
|---|---|
| `ChessEngine.java` | Legal moves, check, draws |
| `AIPlayer.java`, `Difficulty.java` | The opponent and its level table |
| `CardCatalog.java`, `Card*.java` | The cards, one class each |
| `RunController.java`, `ShopManager.java`, `Economy.java` | The run, the shop and the gold |
| `PixelGame.java`, `Px.java`, `Music.java` | The screens, drawing, and the synthesised music |
| `Arena.java` | Plays the levels against each other |

A **3D version** in Godot that uses the same Java rules is in progress in `godot/` (`play3d.cmd`). Its models are not in
this repository, so it does not run from a fresh copy; see [ENGINE_PLAN.md](ENGINE_PLAN.md).
