from pathlib import Path

p = Path("app/src/main/java/com/mostafaei/modiryar/MainActivity.kt")
s = p.read_text()

state_anchor = "            var showHistory by remember { mutableStateOf(false) }"
if "var reportYear by remember" not in s:
    s = "\\n".join(line for line in s.splitlines() if "var showDailyReport by remember" not in line and "var reportDateText by remember" not in line)
    if state_anchor not in s:
        raise SystemExit("Daily report state insertion point missing")
    state = """
            var showDailyReport by remember { mutableStateOf(false) }
            val todayForReport = Calendar.getInstance()
            var reportYear by remember { mutableStateOf(todayForReport.get(Calendar.YEAR).toString()) }
            var reportMonth by remember { mutableStateOf("%02d".format(Locale.ROOT, todayForReport.get(Calendar.MONTH) + 1)) }
            var reportDay by remember { mutableStateOf("%02d".format(Locale.ROOT, todayForReport.get(Calendar.DAY_OF_MONTH))) }"""
    s = s.replace(state_anchor, state_anchor + state, 1)

button = """                        OutlinedButton(onClick = { showDailyReport = true }, modifier = Modifier.fillMaxWidth(), colors = ButtonDefaults.outlinedButtonColors(contentColor = Gold)) {
                            Icon(Icons.Default.History, null); Spacer(Modifier.width(8.dp)); Text("گزارش فروش روزهای گذشته")
                        }
"""
if "گزارش فروش روزهای گذشته" not in s:
    anchor = """                        OutlinedButton(onClick = { showHistory = true }, modifier = Modifier.fillMaxWidth(), colors = ButtonDefaults.outlinedButtonColors(contentColor = Gold)) {
                            Icon(Icons.Default.History, null); Spacer(Modifier.width(8.dp)); Text("سوابق فروش و فاکتورها")
                        }
"""
    if anchor not in s:
        raise SystemExit("Home history button anchor missing")
    s = s.replace(anchor, anchor + button, 1)

start = s.find("                if (showDailyReport) {")
if start >= 0:
    end = s.find("                if (showHistory) {", start)
    if end < 0:
        raise SystemExit("Daily report dialog end anchor missing")
    s = s[:start] + s[end:]

dialog = """                if (showDailyReport) {
                    val selectedDay = runCatching {
                        java.time.LocalDate.of(reportYear.toInt(), reportMonth.toInt(), reportDay.toInt())
                    }.getOrNull()
                    AlertDialog(
                        onDismissRequest = { showDailyReport = false },
                        title = { Text("گزارش فروش روزانه") },
                        text = {
                            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                                Text("تاریخ میلادی را وارد کنید (سال / ماه / روز)", color = Color.LightGray)
                                Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                                    OutlinedTextField(
                                        value = reportYear,
                                        onValueChange = { reportYear = it.filter(Char::isDigit).take(4) },
                                        label = { Text("سال") },
                                        placeholder = { Text("2027") },
                                        singleLine = true,
                                        modifier = Modifier.weight(1.5f),
                                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
                                    )
                                    OutlinedTextField(
                                        value = reportMonth,
                                        onValueChange = { reportMonth = it.filter(Char::isDigit).take(2) },
                                        label = { Text("ماه") },
                                        placeholder = { Text("01") },
                                        singleLine = true,
                                        modifier = Modifier.weight(1f),
                                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
                                    )
                                    OutlinedTextField(
                                        value = reportDay,
                                        onValueChange = { reportDay = it.filter(Char::isDigit).take(2) },
                                        label = { Text("روز") },
                                        placeholder = { Text("01") },
                                        singleLine = true,
                                        modifier = Modifier.weight(1f),
                                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
                                    )
                                }
                                if (selectedDay == null) {
                                    Text("تاریخ معتبر نیست. سال، ماه و روز را بررسی کنید.", color = Color.Red)
                                } else {
                                    val zone = java.time.ZoneId.systemDefault()
                                    val start = selectedDay.atStartOfDay(zone).toInstant().toEpochMilli()
                                    val end = selectedDay.plusDays(1).atStartOfDay(zone).toInstant().toEpochMilli()
                                    val daySales = allSales.filter { it.soldAt >= start && it.soldAt < end }
                                    if (daySales.isEmpty()) {
                                        Text("برای این تاریخ فروشی ثبت نشده است.", color = Color.LightGray)
                                    } else {
                                        Text("مجموع مبلغ فروش", color = Color.LightGray)
                                        Text(money(daySales.sumOf { it.total }), color = Gold, fontWeight = FontWeight.Bold, fontSize = 24.sp)
                                        Text("تعداد کالاهای فروخته‌شده: ${daySales.sumOf { it.quantity }}", color = Color.White)
                                    }
                                }
                            }
                        },
                        confirmButton = { TextButton(onClick = { showDailyReport = false }) { Text("بستن", color = Gold) } }
                    )
                }
"""
history_anchor = "                if (showHistory) {"
if history_anchor not in s:
    raise SystemExit("Daily report dialog insertion point missing")
s = s.replace(history_anchor, dialog + history_anchor, 1)

if 'تاریخ میلادی را وارد کنید (سال / ماه / روز)' not in s or 'daySales.sumOf { it.total }' not in s or 'daySales.sumOf { it.quantity }' not in s:
    raise SystemExit("Gregorian daily report verification failed")
if 'تاریخ شمسی' in s or 'fa_IR@calendar=persian' in s:
    raise SystemExit("Old Jalali report implementation remains")
p.write_text(s)
print("Gregorian daily sales report applied.")
