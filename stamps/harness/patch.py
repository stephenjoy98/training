"""Adds a bench to a MedicRx checkout: `--es bench <folder>` reads every picture in files/<folder> just as the emulator test reads one,
and logs what the app would show. The reading itself isn't touched: python3 patch.py <medic-rx checkout>"""
import sys
root = sys.argv[1] + "/app/src/"
def edit(path, old, new):
    s = open(root + path).read(); assert s.count(old) == 1, (path, old, s.count(old)); open(root + path, "w").write(s.replace(old, new))
ui = "java/io/github/stephenjoy98/medicrx/ui/"
# What ML Kit found and where, for the stamp reader to start from the same words.
edit("main/" + ui + "ScanScreen.kt", "        var found = lines(image); var scale = 1f\n", """        var found = lines(image); var scale = 1f
        fun bench() = Log.i("Bench", "WORDS " + found.flatMap { l -> l.parts(scale).map { p -> "${p.left},${p.top},${p.right},${p.bottom},${l.angle},${p.text.replace(";", " ")}" } }.joinToString(";"))
        bench()
""")
edit("main/" + ui + "ScanScreen.kt", "        val prints = found.flatMap { it.parts(scale) }\n", "        if (scale != 1f) bench()\n        val prints = found.flatMap { it.parts(scale) }\n")
edit("debug/" + ui + "DebugScan.kt", '        val name = intent.getStringExtra("scan_image") ?: return\n', """        intent.getStringExtra("bench")?.let { bench(app, File(app.filesDir, it).listFiles().orEmpty().filter { f -> f.name.endsWith(".jpg") }.sorted()); return }
        val name = intent.getStringExtra("scan_image") ?: return
""")
edit("debug/" + ui + "DebugScan.kt", "object DebugScan {\n", """object DebugScan {
    private fun bench(app: Context, all: List<File>) {
        val file = all.firstOrNull() ?: run { Log.i("Bench", "END"); return }
        val read = BitmapFactory.decodeFile(file.path)
        ScanSession.reset()
        ScanSession.state.value = io.github.stephenjoy98.medicrx.scan.ScanState(step = io.github.stephenjoy98.medicrx.scan.ScanStep.DATE, gtin = "00000000000000", skipped = setOf(1))
        Log.i("Bench", "START ${file.name}")
        val readers = Readers()
        fun again(n: Int) {
            val s = ScanSession.state.value
            val got = (s.lot != null || s.lotAsk != null) && (s.expiry != null || s.expiryAsk != null)
            if (n == 0 || n <= 3 && got) {
                Log.i("Bench", "DONE ${file.name}|${s.lot ?: s.lotAsk?.first ?: ""}|${s.expiry ?: s.expiryAsk?.first ?: ""}|${if (s.expiry != null) "taken" else "asked"}|${6 - n}")
                readers.close(); bench(app, all.drop(1))
            } else readers.read(app, InputImage.fromBitmap(read, 0), { read }, { Log.i("Bench", "READS ${it.replace("\\n", " | ")}") }) { again(n - 1) }
        }
        again(6)
    }

""")
