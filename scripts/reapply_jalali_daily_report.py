from pathlib import Path

p = Path("app/src/main/java/com/mostafaei/modiryar/MainActivity.kt")
s = p.read_text()
calendar = 'android.icu.util.Calendar.getInstance(android.icu.util.ULocale("fa_IR@calendar=persian"))'

if "var showDailyReport by remember" not in s:
    anchor = "            var showHistory by remember { mutableStateOf(false) }"
    if anchor not in s:
        raise SystemExit("Daily report state insertion point missing")
    state = """
            var showDailyReport by remember { mutableStateOf(false) }
            var reportDateText by remember { mutableStateOf(android.icu.util.Calendar.getInstance(android.icu.util.ULocale("fa_IR@calendar=persian")).let { pc -> "%04d/%02d/%02d".format(Locale.ROOT, pc.get(android.icu.util.Calendar.YEAR), pc.get(android.icu.util.Calendar.MONTH) + 1, pc.get(android.icu.util.Calendar.DAY_OF_MONTH)) }) }"""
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
                    val parts = reportDateText.split("/")
                    val jy = parts.getOrNull(0)?.toIntOrNull() ?: 1400
                    val jm = (parts.getOrNull(1)?.toIntOrNull() ?: 1) - 1
                    val jd = parts.getOrNull(2)?.toIntOrNull() ?: 1
                    val selectedDay = remember(reportDateText) {
                        runCatching {
                            require(parts.size == 3 && parts.all { it.isNotBlank() })
                            android.icu.util.Calendar.getInstance(android.icu.util.ULocale("fa_IR@calendar=persian")).apply {
                                isLenient = false
                                clear()
                                set(android.icu.util.Calendar.YEAR, jy)
                                set(android.icu.util.Calendar.MONTH, jm)
                                set(android.icu.util.Calendar.DAY_OF_MONTH, jd)
                                set(android.icu.util.Calendar.HOUR_OF_DAY, 0)
                                set(android.icu.util.Calendar.MINUTE, 0)
                                set(android.icu.util.Calendar.SECOND, 0)
                                set(android.icu.util.Calendar.MILLISECOND, 0)
                            }.also { it.timeInMillis }
                        }.getOrNull()
                    }
                    AlertDialog(
                        onDismissRequest = { showDailyReport = false },
                        title = { Text("گزارش فروش روزانه") },
                        text = {
                            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                OutlinedTextField(
                                    value = reportDateText,
                                    onValueChange = { input ->
                                        reportDateText = input.map { ch -> when (ch) {
                                            '۰' -> '0'; '۱' -> '1'; '۲' -> '2'; '۳' -> '3'; '۴' -> '4'
                                            '۵' -> '5'; '۶' -> '6'; '۷' -> '7'; '۸' -> '8'; '۹' -> '9'
                                            '٠' -> '0'; '١' -> '1'; '٢' -> '2'; '٣' -> '3'; '٤' -> '4'
                                            '٥' -> '5'; '٦' -> '6'; '٧' -> '7'; '٨' -> '8'; '٩' -> '9'
                                            else -> ch
                                        } }.filter { ch -> ch.isDigit() || ch == '/' }.take(10).joinToString("")
                                    },
                                    label = { Text("تاریخ شمسی (سال/ماه/روز)") },
                                    placeholder = { Text("1405/01/01") },
                                    singleLine = true,
                                    modifier = Modifier.fillMaxWidth(),
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
                                )
                                if (selectedDay == null) {
                                    Text("تاریخ واردشده معتبر نیست؛ نمونه: 1405/01/01", color = Color.Red)
                                } else {
                                    val start = selectedDay.timeInMillis
                                    val end = android.icu.util.Calendar.getInstance(android.icu.util.ULocale("fa_IR@calendar=persian")).apply { timeInMillis = start; add(android.icu.util.Calendar.DATE, 1) }.timeInMillis
                                    val daySales = allSales.filter { it.soldAt >= start && it.soldAt < end }
                                    Text("مجموع فروش این روز", color = Color.LightGray)
                                    Text(money(daySales.sumOf { it.total }), color = Gold, fontWeight = FontWeight.Bold, fontSize = 24.sp)
                                    Text("تعداد کالاهای فروخته‌شده: \${daySales.sumOf { it.quantity }}", color = Color.White)
                                }
                            }
                        },
                        confirmButton = { TextButton(onClick = { showDailyReport = false }) { Text("بستن", color = Gold) } }
                    )
                }
"""
    if anchor not in s:
        raise SystemExit("Daily report dialog insertion point missing")
    s = s.replace(anchor, dialog + anchor, 1)

if "android.icu.util.PersianCalendar" in s or "LocalContext.current" in s or "CalendarToday" in s:
    raise SystemExit("Unsupported date-picker references remain")
if "daySales.sumOf { it.total }" not in s or "daySales.sumOf { it.quantity }" not in s:
    raise SystemExit("Daily report aggregate calculations missing")

p.write_text(s)
print("Jalali daily aggregate report applied with Android ICU Persian calendar.")
