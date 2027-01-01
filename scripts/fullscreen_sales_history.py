from pathlib import Path
import re

p = Path('extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/MainActivity.kt')
s = p.read_text()
start = s.find('                if (showHistory) {')
scanner = re.search(r'\n\s*if \(showScanner(?: && !showSale)?\) \{', s[start:])
if start < 0 or scanner is None:
    raise SystemExit('Sales history block boundaries not found')
end = start + scanner.start()
old = s[start:end]
if 'تاریخچه فاکتورهای فروش' not in old:
    raise SystemExit('Expected sales history dialog not found')
body_start = old.find('                    if (invoiceGroups.isEmpty())')
body_end = old.find('                },\n                confirmButton', body_start)
if body_start < 0 or body_end < 0:
    raise SystemExit('Sales history content boundaries not found')
content = old[body_start:body_end]
content = content.replace('else LazyColumn(modifier = Modifier.heightIn(max = 480.dp)', 'else LazyColumn(modifier = Modifier.fillMaxWidth().weight(1f)', 1)
new = '''                if (showHistory) {
                    Dialog(
                        onDismissRequest = { showHistory = false },
                        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false)
                    ) {
                        Surface(modifier = Modifier.fillMaxSize(), color = Ink) {
                            Column(
                                modifier = Modifier.fillMaxSize().padding(16.dp),
                                verticalArrangement = Arrangement.spacedBy(12.dp)
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.SpaceBetween
                                ) {
                                    Text("تاریخچه فاکتورهای فروش", color = Gold, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                                    TextButton(onClick = { showHistory = false }) { Text("بستن", color = Gold) }
                                }
                                ''' + content + '''
                            }
                        }
                    }
                }

'''
s = s[:start] + new + s[end:]
p.write_text(s)
print('Sales invoice history converted to a full-screen dialog.')
