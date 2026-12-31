from pathlib import Path
p = Path("extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/MainActivity.kt")
s = p.read_text()
anchor = """    AlertDialog(
        onDismissRequest=onDismiss,
        title={ Text("سبد فروش چندکالایی") },"""
replacement = """    AlertDialog(
        onDismissRequest=onDismiss,
        modifier = Modifier.fillMaxSize(),
        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false),
        title={ Text("سبد فروش چندکالایی") },"""
if anchor not in s:
    raise SystemExit("Full-screen sales dialog anchor not found")
s = s.replace(anchor, replacement, 1)
old = "Column(Modifier.fillMaxWidth().heightIn(max=450.dp).verticalScroll(rememberScrollState()), verticalArrangement=Arrangement.spacedBy(6.dp))"
new = "Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 4.dp), verticalArrangement=Arrangement.spacedBy(6.dp))"
if old not in s:
    raise SystemExit("Sales dialog content height anchor not found")
s = s.replace(old, new, 1)
checks = {
    "sales dialog uses full available screen": "modifier = Modifier.fillMaxSize()" in s and "DialogProperties(usePlatformDefaultWidth = false)" in s,
    "sales content scrolls within full height": "Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())" in s,
    "camera preview retained": "embedded = true" in s and "if (showCamera)" in s,
    "product picker retained": '"لیست کالاها"' in s,
    "cart total and quantity controls retained": 'Text("جمع کل: "+money(total)' in s and 'Text("+",fontSize=25.sp)' in s and 'Text("−",fontSize=25.sp)' in s,
    "customer credit context retained": "val selectedCustomerId = fixedCustomerId" in s,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit("Full-screen sales dialog verification failed")
p.write_text(s)
print("Sales dialog changed to full-screen layout.")
