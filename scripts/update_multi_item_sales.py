from pathlib import Path
p = Path("extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/MainActivity.kt")
s = p.read_text()
def rep(a,b,label):
 global s
 if a not in s: raise SystemExit("Missing anchor: "+label)
 s=s.replace(a,b,1)
rep("            customers = activeCustomers,\n            fixedCustomerId = saleForCustomerId,","            fixedCustomerId = saleForCustomerId,\n            loadProducts = { dao.getAll() },","dialog call")
rep("@Composable private fun SaleDialog(\n    customers: List<Customer>,\n    fixedCustomerId: Long? = null,","@Composable private fun SaleDialog(\n    fixedCustomerId: Long? = null,\n    loadProducts: suspend () -> List<Product>,","dialog signature")
rep("    var creditSale by remember(fixedCustomerId) { mutableStateOf(fixedCustomerId != null) }\n    var selectedCustomerId by remember(fixedCustomerId) { mutableStateOf<Long?>(fixedCustomerId) }\n    var customerMenuExpanded by remember { mutableStateOf(false) }","    val selectedCustomerId = fixedCustomerId\n    var productListExpanded by remember { mutableStateOf(false) }\n    var registeredProducts by remember { mutableStateOf<List<Product>>(emptyList()) }\n    var productSearch by remember { mutableStateOf(\"\") }","dialog state")
a='''                if (fixedCustomerId == null) {
                    Text("نوع پرداخت", color = Gold, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                        OutlinedButton(onClick = { creditSale = false; selectedCustomerId = null }, modifier = Modifier.weight(1f)) { Text(if (!creditSale) "✓ نقدی" else "نقدی") }
                        OutlinedButton(onClick = { creditSale = true }, modifier = Modifier.weight(1f)) { Text(if (creditSale) "✓ نسیه" else "نسیه") }
                    }
                }
                if (creditSale) {
                    val selectedCustomer = customers.firstOrNull { it.id == selectedCustomerId }
                    if (fixedCustomerId != null) Text("ثبت فاکتور نسیه برای: " + (selectedCustomer?.name ?: "مشتری"), color = Gold, fontWeight = FontWeight.Bold)
                    else Box {
                        OutlinedButton(onClick = { customerMenuExpanded = true }, modifier = Modifier.fillMaxWidth()) { Text(selectedCustomer?.name ?: "انتخاب مشتری (اجباری)") }
                        DropdownMenu(expanded = customerMenuExpanded, onDismissRequest = { customerMenuExpanded = false }) {
                            customers.forEach { customer -> DropdownMenuItem(text = { Text(customer.name) }, onClick = { selectedCustomerId = customer.id; customerMenuExpanded = false }) }
                        }
                    }
                    if (customers.isEmpty()) Text("ابتدا از بخش حساب مشتریان، مشتری ثبت کنید.", color = Color.Red, fontSize = 12.sp)
                }
'''
rep(a,'''                if (fixedCustomerId != null) {
                    Text("افزودن کالا به حساب مشتری", color = Gold, fontWeight = FontWeight.Bold)
                }
''',"remove payment choices")
a='''                Button(onClick=onScan,modifier=Modifier.fillMaxWidth()){
                    Icon(Icons.Default.QrCodeScanner,null); Spacer(Modifier.width(5.dp)); Text("اسکن پیوسته با دوربین")
                }
                if(info.isNotBlank()) Text(info,color=Gold,fontSize=12.sp)'''
b='''                Button(onClick=onScan,modifier=Modifier.fillMaxWidth()){
                    Icon(Icons.Default.QrCodeScanner,null); Spacer(Modifier.width(5.dp)); Text("اسکن پیوسته با دوربین")
                }
                OutlinedButton(onClick = {
                    productListExpanded = !productListExpanded
                    if (productListExpanded) scope.launch { registeredProducts = loadProducts().sortedBy { it.name } }
                }, modifier = Modifier.fillMaxWidth()) {
                    Text(if (productListExpanded) "بستن لیست کالاها" else "لیست کالاها")
                }
                if (productListExpanded) {
                    OutlinedTextField(value = productSearch, onValueChange = { productSearch = it },
                        modifier = Modifier.fillMaxWidth(), label = { Text("جست‌وجوی نام یا بارکد کالا") }, singleLine = true)
                    Column(Modifier.fillMaxWidth().heightIn(max = 190.dp).verticalScroll(rememberScrollState()),
                        verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        val visibleProducts = registeredProducts.filter {
                            productSearch.isBlank() || it.name.contains(productSearch.trim(), ignoreCase = true) ||
                                it.barcode.contains(productSearch.trim(), ignoreCase = true)
                        }
                        if (visibleProducts.isEmpty()) Text("کالایی پیدا نشد.", color = Color.LightGray)
                        else visibleProducts.forEach { product ->
                            OutlinedButton(onClick = {
                                if (product.stock <= 0) info = "موجودی کالا تمام شده است: " + product.name
                                else {
                                    val index = cart.indexOfFirst { it.product.id == product.id }
                                    if (index >= 0) {
                                        val line = cart[index]
                                        if (line.quantity < product.stock) cart[index] = line.copy(quantity = line.quantity + 1)
                                        else info = "موجودی کافی نیست: " + product.name
                                    } else cart.add(0, SaleCartLine(product, 1))
                                    if (product.stock > 0) info = "اضافه شد: " + product.name
                                }
                            }, enabled = product.stock > 0, modifier = Modifier.fillMaxWidth()) {
                                Column(Modifier.fillMaxWidth()) {
                                    Text(product.name, color = Color.White, fontWeight = FontWeight.Bold)
                                    Text(money(product.retailPrice) + "  •  موجودی: " + product.stock + "  •  بارکد: " + product.barcode,
                                        color = Gold, fontSize = 11.sp)
                                }
                            }
                        }
                    }
                }
                if(info.isNotBlank()) Text(info,color=Gold,fontSize=12.sp)'''
rep(a,b,"product picker")
rep("onClick={if(cart.isNotEmpty() && (!creditSale || selectedCustomerId != null))onConfirm(cart.toList(), if (creditSale) selectedCustomerId else null)},enabled=cart.isNotEmpty() && (!creditSale || selectedCustomerId != null)","onClick={if(cart.isNotEmpty())onConfirm(cart.toList(), selectedCustomerId)},enabled=cart.isNotEmpty()","confirm")
checks={
"payment choices removed":"نوع پرداخت" not in s and "creditSale" not in s,
"customer account flow retained":"fixedCustomerId = saleForCustomerId" in s and "val selectedCustomerId = fixedCustomerId" in s,
"product list and database loading":"لیست کالاها" in s and "loadProducts = { dao.getAll() }" in s,
"tap adds exact product":"SaleCartLine(product, 1)" in s,
"stock cap on repeated selection":"line.quantity < product.stock" in s,
"barcode scanning retained":"اسکن پیوسته با دوربین" in s,
"quantity controls retained":'Text("−",fontSize=25.sp)' in s and 'Text("+",fontSize=25.sp)' in s,
"total retained":'Text("جمع کل: "+money(total)' in s,
"confirm retains customer context":"onConfirm(cart.toList(), selectedCustomerId)" in s}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit("Multi-item sales verification failed")
p.write_text(s)
print("Multi-item sales changes applied.")
