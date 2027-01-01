from pathlib import Path

p = Path('app/src/main/java/com/mostafaei/modiryar/MainActivity.kt')
s = p.read_text()
start = s.find('                if (showCustomers) {')
end = s.find('                if (deleteCustomerCandidate != null) {', start)
if start < 0 or end < 0:
    raise SystemExit('Customer account block boundaries not found')
block = s[start:end]
if 'AlertDialog(' not in block or 'حساب مشتریان و بدهی‌ها' not in block:
    raise SystemExit('Expected customer AlertDialog not found')
text_start = block.find('                        text = {')
confirm_start = block.find('                        confirmButton =', text_start)
if text_start < 0 or confirm_start < 0:
    raise SystemExit('Customer dialog content boundaries not found')
content = block[text_start + len('                        text = {'):confirm_start].rstrip()
if content.endswith('},'):
    content = content[:-2].rstrip()
if content.endswith('}'):
    content = content[:-1] + '}\n'
old_column = 'Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {'
if old_column not in content:
    raise SystemExit('Customer content column anchor not found')
content = content.replace(old_column, 'Column(modifier = Modifier.fillMaxWidth().weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {', 1)
old_list = 'LazyColumn(modifier = Modifier.heightIn(max = 430.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {'
new_list = 'LazyColumn(modifier = Modifier.fillMaxWidth().weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {'
if old_list not in content:
    raise SystemExit('Customer list sizing anchor not found')
content = content.replace(old_list, new_list, 1)
item_tail = '''                                            }
                                        }
                                    }
                                }'''
if item_tail not in content:
    raise SystemExit('Customer card closing anchor not found')
content = content.replace(item_tail, '''                                            }
                                        }
                                        Divider(color = Color(0xFF454545), thickness = 1.dp)
                                    }
                                }''', 1)
new_block = '''                if (showCustomers) {
                    Dialog(
                        onDismissRequest = { showCustomers = false },
                        properties = androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth = false)
                    ) {
                        Surface(modifier = Modifier.fillMaxSize(), color = Ink) {
                            Column(modifier = Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                                Row(modifier = Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                                    Text("حساب مشتریان و بدهی‌ها", color = Gold, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                                    TextButton(onClick = { showCustomers = false }) { Text("بستن", color = Gold) }
                                }
''' + content + ''' 
                            }
                        }
                    }
                }
'''
s = s[:start] + new_block + s[end:]
checks = {
    'customer accounts use a full-screen dialog': 'DialogProperties(usePlatformDefaultWidth = false)' in new_block and 'Surface(modifier = Modifier.fillMaxSize()' in new_block,
    'customer list fills available height': 'LazyColumn(modifier = Modifier.fillMaxWidth().weight(1f)' in new_block,
    'customer rows have visual separators': 'Divider(color = Color(0xFF454545), thickness = 1.dp)' in new_block,
    'existing customer invoice/payment actions retained': all(x in new_block for x in ['افزودن کالا به حساب مشتری', 'پرداخت بخشی', 'تسویه کامل', 'حذف حساب مشتری']),
}
for label, ok in checks.items():
    print(('PASS' if ok else 'FAIL') + ': ' + label)
if not all(checks.values()):
    raise SystemExit('Customer account UI verification failed')
p.write_text(s)
print('Full-screen customer accounts and row separators applied.')
