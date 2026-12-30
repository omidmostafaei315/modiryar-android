from pathlib import Path
p=Path('extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/MainActivity.kt')
s=p.read_text()
def replace(a,b,n):
 global s
 if a not in s: raise SystemExit('Missing '+n)
 s=s.replace(a,b,1)
replace('            var showSale by remember { mutableStateOf(false) }','            var showSale by remember { mutableStateOf(false) }\n            var saleForCustomerId by remember { mutableStateOf<Long?>(null) }','sale state')
replace('                                                Text("مانده بدهی: ${money(customerDebt)}", color = Color.White, fontWeight = FontWeight.Bold)\n                                                if (customerInvoices.isEmpty())','                                                Text("مانده بدهی: ${money(customerDebt)}", color = Color.White, fontWeight = FontWeight.Bold)\n                                                OutlinedButton(onClick = { saleForCustomerId = customer.id; showSale = true }, modifier = Modifier.fillMaxWidth(), colors = ButtonDefaults.outlinedButtonColors(contentColor = Gold)) { Text("افزودن کالا به حساب مشتری") }\n                                                if (customerInvoices.isEmpty())','customer button')
replace('                                                    val balance = (invoiceTotal - paid).coerceAtLeast(0)\n                                                    allPayments.filter','''                                                    val balance = (invoiceTotal - paid).coerceAtLeast(0)
                                                    var invoiceExpanded by remember(invoiceId) { mutableStateOf(false) }
                                                    TextButton(onClick = { invoiceExpanded = !invoiceExpanded }) { Text(if (invoiceExpanded) "بستن جزئیات فاکتور $invoiceId" else "مشاهده کالاهای فاکتور $invoiceId", color = Gold) }
                                                    if (invoiceExpanded) {
                                                        group.forEach { item ->
                                                            Text("${item.productName} × ${item.quantity}", color = Color.White, fontWeight = FontWeight.Medium, fontSize = 12.sp)
                                                            Text("${money(item.unitPrice)} × ${item.quantity} = ${money(item.total)}", color = Gold, fontSize = 11.sp)
                                                        }
                                                        Text("جمع فاکتور: ${money(invoiceTotal)}", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 12.sp)
                                                    }
                                                    allPayments.filter''','invoice details')
replace('''                if (showSale) SaleDialog(
            customers = activeCustomers,''','''                if (showSale) SaleDialog(
            customers = activeCustomers,
            fixedCustomerId = saleForCustomerId,''','SaleDialog call')
replace('onDismiss = { showSale = false; showScannerState = false; saleScannedBarcode = "" }','onDismiss = { showSale = false; saleForCustomerId = null; showScannerState = false; saleScannedBarcode = "" }','dismiss')
replace('                showSale=false\n                showScannerState=false','                showSale=false\n                saleForCustomerId=null\n                showScannerState=false','clear state')
replace('    customers: List<Customer>,\n    scannedBarcode: String,','    customers: List<Customer>,\n    fixedCustomerId: Long? = null,\n    scannedBarcode: String,','dialog parameter')
replace('    var creditSale by remember { mutableStateOf(false) }\n    var selectedCustomerId by remember { mutableStateOf<Long?>(null) }','    var creditSale by remember(fixedCustomerId) { mutableStateOf(fixedCustomerId != null) }\n    var selectedCustomerId by remember(fixedCustomerId) { mutableStateOf<Long?>(fixedCustomerId) }','fixed customer state')
replace('''                Text("نوع پرداخت", color = Gold, fontWeight = FontWeight.Bold)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                    OutlinedButton(onClick = { creditSale = false; selectedCustomerId = null }, modifier = Modifier.weight(1f)) { Text(if (!creditSale) "✓ نقدی" else "نقدی") }
                    OutlinedButton(onClick = { creditSale = true }, modifier = Modifier.weight(1f)) { Text(if (creditSale) "✓ نسیه" else "نسیه") }
                }
                if (creditSale) {
                    val selectedCustomer = customers.firstOrNull { it.id == selectedCustomerId }
                    Box {
                        OutlinedButton(onClick = { customerMenuExpanded = true }, modifier = Modifier.fillMaxWidth()) { Text(selectedCustomer?.name ?: "انتخاب مشتری (اجباری)") }
                        DropdownMenu(expanded = customerMenuExpanded, onDismissRequest = { customerMenuExpanded = false }) {
                            customers.forEach { customer -> DropdownMenuItem(text = { Text(customer.name) }, onClick = { selectedCustomerId = customer.id; customerMenuExpanded = false }) }
                        }
                    }
                    if (customers.isEmpty()) Text("ابتدا از بخش حساب مشتریان، مشتری ثبت کنید.", color = Color.Red, fontSize = 12.sp)
                }''','''                if (fixedCustomerId == null) {
                    Text("نوع پرداخت", color = Gold, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                        OutlinedButton(onClick = { creditSale = false; selectedCustomerId = null }, modifier = Modifier.weight(1f)) { Text(if (!creditSale) "✓ نقدی" else "نقدی") }
                        OutlinedButton(onClick = { creditSale = true }, modifier = Modifier.weight(1f)) { Text(if (creditSale) "✓ نسیه" else "نسیه") }
                    }
                }
                if (creditSale) {
                    val selectedCustomer = customers.firstOrNull { it.id == selectedCustomerId }
                    if (fixedCustomerId != null) Text("ثبت فاکتور نسیه برای: ${selectedCustomer?.name ?: "مشتری"}", color = Gold, fontWeight = FontWeight.Bold)
                    else Box {
                        OutlinedButton(onClick = { customerMenuExpanded = true }, modifier = Modifier.fillMaxWidth()) { Text(selectedCustomer?.name ?: "انتخاب مشتری (اجباری)") }
                        DropdownMenu(expanded = customerMenuExpanded, onDismissRequest = { customerMenuExpanded = false }) {
                            customers.forEach { customer -> DropdownMenuItem(text = { Text(customer.name) }, onClick = { selectedCustomerId = customer.id; customerMenuExpanded = false }) }
                        }
                    }
                    if (customers.isEmpty()) Text("ابتدا از بخش حساب مشتریان، مشتری ثبت کنید.", color = Color.Red, fontSize = 12.sp)
                }''','lock payment type')
checks={'customer sale entry':'saleForCustomerId = customer.id' in s,'locked customer':'fixedCustomerId: Long? = null' in s and 'mutableStateOf<Long?>(fixedCustomerId)' in s,'invoice item details':'مشاهده کالاهای فاکتور' in s and 'group.forEach { item ->' in s,'credit invoice':'customerId=selectedCustomerId' in s,'stock transaction':'dao.sell(p.id,line.quantity)' in s}
for k,v in checks.items(): print(('PASS' if v else 'FAIL')+': '+k)
if not all(checks.values()): raise SystemExit('Feature verification failed')
p.write_text(s)
