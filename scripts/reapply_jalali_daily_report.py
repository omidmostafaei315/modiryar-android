from pathlib import Path

p = Path("app/src/main/java/com/mostafaei/modiryar/MainActivity.kt")
s = p.read_text()

if "var showDailyReport by remember" not in s:
    anchor = "            var showHistory by remember { mutableStateOf(false) }"
    if anchor not in s:
        raise SystemExit("Daily report state insertion point missing")
    state = """\n            var showDailyReport by remember { mutableStateOf(false) }
            var reportDateText by remember { mutableStateOf(android.icu.util.PersianCalendar().let { pc -> "%04d/%02d/%02d".format(Locale.ROOT, pc.get(android.icu.util.Calendar.YEAR), pc.get(android.icu.util.Calendar.MONTH) + 1, pc.get(android.icu.util.Calendar.DAY_OF_MONTH)) }) }"""
    s = s.replace(anchor, anchor + state, 1)

if "گزارش فروش روزهای گذشته" not in s:
    anchor = "                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {"
    button = """                        OutlinedButton(onClick = { showDailyReport = true }, modifier = Modifier.fillMaxWidth(), colors = ButtonDefaults.outlinedButtonColors(contentColor = Gold)) {
                            Icon(Icons.Default.History, null); Spacer(Modifier.width(8.dp)); Text("گزارش فروش روزهای گذشته")
                        }
"""
    if anchor not in s:
        raise SystemExit("Daily report button insertion point missing")
    s = s.replace(anchor, button + anchor, 1)

if "انتخاب تاریخ شمسی" not in s:
    anchor = "                if (showHistory) {"
    dialog = """                if (showDailyReport) {
                    val context = LocalContext.current
                    val parts = reportDateText.split("/")
                    val jy = parts.getOrNull(0)?.toIntOrNull() ?: 1400
                    val jm = (parts.getOrNull(1)?.toIntOrNull() ?: 1) - 1
                    val jd = parts.getOrNull(2)?.toIntOrNull() ?: 1
                    val selectedDay = remember(reportDateText) {
                        runCatching {
                            android.icu.util.PersianCalendar().apply {
                                isLenient = false
                                clear()
                                set(android.icu.util.Calendar.YEAR, jy)
                                set(android.icu.util.Calendar.MONTH, jm)
                                set(android.icu.util.Calendar.DAY_OF_MONTH, jd)
                            }.also { it.timeInMillis }
                        }.getOrNull()
                    }
                    AlertDialog(
                        onDismissRequest = { showDailyReport = false },
                        title = { Text("گزارش فروش روزانه") },
                        text = {
                            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                OutlinedButton(onClick = {
                                    val config = android.content.res.Configuration(context.resources.configuration).apply { setLocale(Locale("fa", "IR")) }
                                    val pickerContext = context.createConfigurationContext(config)
                                    val initial = selectedDay ?: android.icu.util.PersianCalendar()
                                    android.app.DatePickerDialog(pickerContext, { _, year, month, day ->
                                        reportDateText = "%04d/%02d/%02d".format(Locale.ROOT, year, month + 1, day)
                                    }, initial.get(android.icu.util.Calendar.YEAR), initial.get(android.icu.util.Calendar.MONTH), initial.get(android.icu.util.Calendar.DAY_OF_MONTH)).show()
                                }, modifier = Modifier.fillMaxWidth()) {
                                    Icon(Icons.Default.CalendarToday, null)
                                    Spacer(Modifier.width(8.dp))
                                    Text("انتخاب تاریخ شمسی: $reportDateText")
                                }
                                if (selectedDay == null) {
                                    Text("تاریخ انتخاب‌شده معتبر نیست.", color = Color.Red)
                                } else {
                                    val start = selectedDay.timeInMillis
                                    val end = android.icu.util.PersianCalendar().apply { timeInMillis = start; add(android.icu.util.Calendar.DATE, 1) }.timeInMillis
                                    val daySales = allSales.filter { it.soldAt >= start && it.soldAt < end }
                                    Text("مجموع فروش این روز", color = Color.LightGray)
                                    Text(money(daySales.sumOf { it.total }), color = Gold, fontWeight = FontWeight.Bold, fontSize = 24.sp)
                                    Text("تعداد کالاهای فروخته‌شده: ${daySales.sumOf { it.quantity }}", color = Color.White)
                                }
                            }
                        },
                        confirmButton = { TextButton(onClick = { showDailyReport = false }) { Text("بستن", color = Gold) } }
                    )
                }
"""
    if anchor not in s:
        raise SystemExit("Daily report dialog insertion point missing: expected showHistory block")
    s = s.replace(anchor, dialog + anchor, 1)

p.write_text(s)
print("Jalali daily aggregate report applied.")
