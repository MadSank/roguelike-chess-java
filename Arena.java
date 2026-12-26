import java.util.*;
import java.util.concurrent.*;

/**
 * Measures how strong the opponent is at each level, by letting levels play each other.
 *
 * Plain chess, no cards: every opening is a random army set up as the game does it, and is
 * played twice with colours swapped, so neither side gains from a lucky setup.
 *
 * Run: java -cp out Arena [openings per pair] [games at once]
 * Prints one line per pairing: score, the Elo gap it implies, and a 95% range.
 */
public class Arena {
    private static final int MAX_PLIES = 240;   // then it counts as a draw
    private static final int[][] PAIRS = {{1, 2}, {2, 3}, {3, 4}, {4, 5}, {5, 6}, {6, 7}, {7, 8}, {8, 11}, {11, 14}};

    public static void main(String[] args) throws Exception {
        int openings = args.length > 0 ? Integer.parseInt(args[0]) : 20;
        int threads = args.length > 1 ? Integer.parseInt(args[1]) : 4;
        ExecutorService pool = Executors.newFixedThreadPool(threads);
        Map<String, List<Future<double[]>>> results = new LinkedHashMap<>();
        for (int[] pair : PAIRS) {
            List<Future<double[]>> list = new ArrayList<>();
            for (int o = 0; o < openings; o++) {
                final int opening = o;
                list.add(pool.submit(() -> playBothColours(pair[0], pair[1], opening)));
            }
            results.put(pair[0] + "," + pair[1], list);
        }
        System.out.println("weaker,stronger,openings,stronger_score,elo_gap,elo_low,elo_high,mean_depth_stronger");
        for (Map.Entry<String, List<Future<double[]>>> e : results.entrySet()) {
            // Each opening gives one number, 0 to 1: the stronger side's share of its two games.
            double sum = 0, squares = 0, depth = 0;
            for (Future<double[]> f : e.getValue()) {
                double[] r = f.get();
                sum += r[0];
                squares += r[0] * r[0];
                depth += r[1];
            }
            double mean = sum / openings;
            double sd = Math.sqrt(Math.max(0, (squares - openings * mean * mean) / Math.max(1, openings - 1)));
            double margin = 1.96 * sd / Math.sqrt(openings);
            System.out.printf(Locale.ROOT, "%s,%d,%.3f,%.0f,%.0f,%.0f,%.1f%n", e.getKey(), openings, mean,
                elo(mean, openings), elo(mean - margin, openings), elo(mean + margin, openings), depth / openings);
        }
        pool.shutdown();
    }

    /** The Elo gap that would give this score, kept finite when one side wins everything. */
    static double elo(double score, int openings) {
        double edge = 1.0 / (4 * openings);
        double s = Math.min(1 - edge, Math.max(edge, score));
        return 400 * Math.log10(s / (1 - s));
    }

    private static double[] playBothColours(int weaker, int stronger, int opening) {
        double[] asWhite = play(stronger, weaker, opening, true);
        double[] asBlack = play(weaker, stronger, opening, false);
        return new double[] {(asWhite[0] + 1 - asBlack[0]) / 2, (asWhite[1] + asBlack[1]) / 2};
    }

    /** One game. Returns White's result (1, 0.5 or 0) and the mean depth the measured side reached. */
    private static double[] play(int white, int black, int opening, boolean measureWhite) {
        GameState state = new GameState();
        new Chess960Setup(opening).setupCustomChess960Board(state, army());
        ChessEngine engine = new ChessEngine(state);
        AIPlayer[] players = {
            new AIPlayer(Difficulty.forLevel(white), new Random(opening * 31L + 1)),
            new AIPlayer(Difficulty.forLevel(black), new Random(opening * 31L + 2))};
        double depth = 0;
        int counted = 0;
        for (int ply = 0; ply < MAX_PLIES && !state.gameOver; ply++) {
            boolean whiteMoves = state.whiteToMove;
            AIPlayer player = players[whiteMoves ? 0 : 1];
            Move move = player.chooseMove(state);
            if (move == null || !engine.applyMove(move)) throw new IllegalStateException("illegal move " + move);
            if (whiteMoves == measureWhite && player.getDepthReached() > 0) {
                depth += player.getDepthReached();
                counted++;
            }
        }
        String result = state.gameResult;
        double score = result.startsWith("1-0") ? 1 : result.startsWith("0-1") ? 0 : 0.5;
        return new double[] {score, counted == 0 ? 0 : depth / counted};
    }

    private static List<Piece> army() {
        List<Piece> army = new ArrayList<>();
        for (int i = 0; i < 8; i++) army.add(new Pawn(true));
        for (int i = 0; i < 2; i++) {
            army.add(new Rook(true));
            army.add(new Knight(true));
            army.add(new Bishop(true));
        }
        army.add(new Queen(true));
        return army;
    }
}
