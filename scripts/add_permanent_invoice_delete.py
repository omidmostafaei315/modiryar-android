from pathlib import Path
import re
root=Path("extracted/modiryar/app/src/main/java/com/mostafaei/modiryar")
dbp=root/"data/StoreDb.kt"; mp=root/"MainActivity.kt"
d=dbp.read_text(); s=mp.read_text()
if "data class DeletedInvoice" not in d:
    entity="""@Entity(tableName = "deleted_invoice_balances")
data class DeletedInvoice(
    @PrimaryKey val invoiceId: Long,
    val customerId: Long,
    val total: Long,
    val profit: Long,
    val soldAt: Long
)
@Dao
interface DeletedInvoiceDao {
    @Query("SELECT * FROM deleted_invoice_balances ORDER BY soldAt DESC")
    fun observeAll(): Flow<List<DeletedInvoice>>
    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insert(item: DeletedInvoice)
}
"""
    d=d.replace("@Database(",entity+"\n@Database(",1)
m=re.search(r'@Database\(entities = \[(.*?)\], version = (\d+), exportSchema = false\)',d,re.S)
if not m: raise SystemExit("Room database declaration missing")
ents=m.group(1); oldv=int(m.group(2)); newv=oldv+1
if "DeletedInvoice::class" not in ents:
    d=d[:m.start(1)]+ents.rstrip()+", DeletedInvoice::class"+d[m.end(1):]
m=re.search(r'@Database\(entities = \[(.*?)\], version = (\d+), exportSchema = false\)',d,re.S)
d=d[:m.start(2)]+str(newv)+d[m.end(2):]
if "abstract fun deletedInvoices()" not in d:
    d=d.replace("abstract class StoreDb : RoomDatabase() {","abstract class StoreDb : RoomDatabase() {\n    abstract fun deletedInvoices(): DeletedInvoiceDao",1)
mn=f"MIGRATION_{oldv}_{newv}"
if mn not in d:
    mig=f'''        private val {mn} = object : Migration({oldv}, {newv}) {{
            override fun migrate(db: SupportSQLiteDatabase) {{
                db.execSQL("CREATE TABLE IF NOT EXISTS `deleted_invoice_balances` (`invoiceId` INTEGER NOT NULL, `customerId` INTEGER NOT NULL, `total` INTEGER NOT NULL, `profit` INTEGER NOT NULL, `soldAt` INTEGER NOT NULL, PRIMARY KEY(`invoiceId`))")
            }}
        }}
'''
    d=d.replace("        @Volatile private var INSTANCE: StoreDb? = null",mig+"\n        @Volatile private var INSTANCE: StoreDb? = null",1)
chain=re.search(r'\.addMigrations\(([^)]*)\)',d)
if not chain: raise SystemExit("Room migration chain missing")
if mn not in chain.group(1):
    args=chain.group(1).strip()
    d=d[:chain.start(1)]+args+", "+mn+d[chain.end(1):]
if "suspend fun deleteInvoice(invoiceId: Long)" not in d:
    d=d.replace('    @Query("DELETE FROM sales") suspend fun deleteAll()','    @Query("DELETE FROM sales") suspend fun deleteAll()\n    @Query("DELETE FROM sales WHERE invoiceId = :invoiceId OR (invoiceId = 0 AND id = :invoiceId)") suspend fun deleteInvoice(invoiceId: Long)',1)
dbp.write_text(d)

# MainActivity lives in the parent package; import the Room entity explicitly.
deleted_import = "import com.mostafaei.modiryar.data.DeletedInvoice"
if deleted_import not in s:
    package_line = "package com.mostafaei.modiryar"
    if package_line not in s: raise SystemExit("MainActivity package declaration missing")
    s = s.replace(package_line, package_line + "\n\n" + deleted_import, 1)

if "var deleteInvoiceCandidate" not in s:
    s=s.replace('            var showHistory by remember { mutableStateOf(false) }','            var showHistory by remember { mutableStateOf(false) }\n            var deleteInvoiceCandidate by remember { mutableStateOf<List<Sale>?>(null) }',1)
if "val deletedInvoices by db.deletedInvoices()" not in s:
    anchor='            val allPayments by db.customerPayments().observeAll().collectAsState(initial = emptyList())'
    if anchor not in s: raise SystemExit("Payment observation anchor missing")
    s=s.replace(anchor,anchor+'\n            val deletedInvoices by db.deletedInvoices().observeAll().collectAsState(initial = emptyList())',1)
old='val customerDebt = customerInvoices.sumOf { group -> (group.sumOf { it.total } - allPayments.filter { it.invoiceId == (if (group.first().invoiceId == 0L) group.first().id else group.first().invoiceId) }.sumOf { it.amount }).coerceAtLeast(0) }'
if old in s:
    s=s.replace(old,old+' + deletedInvoices.filter { it.customerId == customer.id }.sumOf { item -> (item.total - allPayments.filter { it.invoiceId == item.invoiceId }.sumOf { it.amount }).coerceAtLeast(0) }',1)
elif "deletedInvoices.filter { it.customerId == customer.id }" not in s:
    raise SystemExit("Customer debt calculation missing")
# Place a compact delete action inside the expanded invoice details, not on the collapsed invoice row.
delete_button = 'TextButton(onClick = { deleteInvoiceCandidate = invoiceLines }) { Text("حذف", color = Color.Red) }'
if delete_button not in s:
    lines = s.splitlines()
    loop_idx = next((i for i, line in enumerate(lines) if 'invoiceLines.forEach { item ->' in line), -1)
    price_idx = next((i for i, line in enumerate(lines) if 'money(item.unitPrice)' in line and i > loop_idx), -1)
    if loop_idx < 0 or price_idx < 0:
        raise SystemExit("Expanded invoice details item block missing")
    loop_indent = len(lines[loop_idx]) - len(lines[loop_idx].lstrip())
    close_idx = next((i for i in range(price_idx + 1, len(lines)) if lines[i].strip() == '}' and len(lines[i]) - len(lines[i].lstrip()) == loop_indent), -1)
    if close_idx < 0:
        raise SystemExit("Expanded invoice details closing anchor missing")
    lines.insert(close_idx + 1, ' ' * loop_indent + delete_button)
    s = '\n'.join(lines) + ('\n' if s.endswith('\n') else '')
elif 'Text("حذف دائمی", color = Color.Red)' in s:
    s = s.replace('Text("حذف دائمی", color = Color.Red)', 'Text("حذف", color = Color.Red)')
if "if (deleteInvoiceCandidate != null)" not in s:
    dialog="""                if (deleteInvoiceCandidate != null) {
                    val selectedInvoice = deleteInvoiceCandidate!!
                    val first = selectedInvoice.first()
                    val invoiceId = if (first.invoiceId == 0L) first.id else first.invoiceId
                    AlertDialog(
                        onDismissRequest = { deleteInvoiceCandidate = null },
                        title = { Text("حذف دائمی فاکتور") },
                        text = { Text("این فاکتور برای همیشه از تاریخچه حذف می‌شود. موجودی کالا، قیمت‌ها، بدهی مشتری و پرداخت‌های قبلی تغییر نمی‌کنند. ادامه می‌دهید؟") },
                        confirmButton = { TextButton(onClick = {
                            lifecycleScope.launch {
                                db.withTransaction {
                                    if (first.customerId != null) db.deletedInvoices().insert(DeletedInvoice(invoiceId, first.customerId!!, selectedInvoice.sumOf { it.total }, selectedInvoice.sumOf { it.profit }, first.soldAt))
                                    db.sales().deleteInvoice(invoiceId)
                                }
                                deleteInvoiceCandidate = null
                            }
                        }) { Text("حذف برای همیشه", color = Color.Red) } },
                        dismissButton = { TextButton(onClick = { deleteInvoiceCandidate = null }) { Text("انصراف", color = Gold) } }
                    )
                }
"""
    anchor='                if (showHistory) {'
    if anchor not in s: raise SystemExit("History dialog anchor missing")
    s=s.replace(anchor,dialog+anchor,1)
# Preserve payment access for customer invoices after their sales-history rows are deleted.
if "paymentInvoiceId = deleted.invoiceId" not in s:
    marker = "                                                if (customerDebt == 0L) {"
    extra = """                                                deletedInvoices.filter { it.customerId == customer.id }.forEach { deleted ->
                                                    val paid = allPayments.filter { it.invoiceId == deleted.invoiceId }.sumOf { it.amount }
                                                    val balance = (deleted.total - paid).coerceAtLeast(0)
                                                    Text("فاکتور حذف‌شده ${deleted.invoiceId}  •  مانده: ${money(balance)}", color = Color.White, fontSize = 12.sp)
                                                    allPayments.filter { it.invoiceId == deleted.invoiceId }.sortedByDescending { it.paidAt }.forEach { payment ->
                                                        Text("پرداخت: ${money(payment.amount)}  •  ${SimpleDateFormat("yyyy/MM/dd  HH:mm", Locale.getDefault()).format(Date(payment.paidAt))}", color = Color.LightGray, fontSize = 11.sp)
                                                    }
                                                    if (balance > 0) Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                                        TextButton(onClick = { paymentInvoiceId = deleted.invoiceId; paymentAmount = "" }) { Text("پرداخت بخشی", color = Gold) }
                                                        TextButton(onClick = { paymentInvoiceId = deleted.invoiceId; paymentAmount = balance.toString() }) { Text("تسویه کامل", color = Gold) }
                                                    } else Text("فاکتور حذف‌شده ${deleted.invoiceId}  •  تسویه شده", color = Color.LightGray, fontSize = 12.sp)
                                                }
"""
    if marker not in s: raise SystemExit("Deleted invoice customer-card anchor missing")
    s = s.replace(marker, extra + "\n" + marker, 1)
old_payment = """                    val alreadyPaid = allPayments.filter { it.invoiceId == paymentInvoiceId }.sumOf { it.amount }
                    val remaining = ((targetInvoice?.sumOf { it.total } ?: 0L) - alreadyPaid).coerceAtLeast(0)"""
new_payment = """                    val retainedInvoice = deletedInvoices.firstOrNull { it.invoiceId == paymentInvoiceId }
                    val invoiceTotal = targetInvoice?.sumOf { it.total } ?: retainedInvoice?.total ?: 0L
                    val alreadyPaid = allPayments.filter { it.invoiceId == paymentInvoiceId }.sumOf { it.amount }
                    val remaining = (invoiceTotal - alreadyPaid).coerceAtLeast(0)"""
if old_payment in s: s = s.replace(old_payment, new_payment, 1)
elif "val retainedInvoice = deletedInvoices.firstOrNull" not in s: raise SystemExit("Retained invoice payment balance anchor missing")
old_customer = """                            val invoice = targetInvoice?.firstOrNull()
                            val customerId = invoice?.customerId"""
new_customer = """                            val invoice = targetInvoice?.firstOrNull()
                            val customerId = invoice?.customerId ?: retainedInvoice?.customerId"""
if old_customer in s: s = s.replace(old_customer, new_customer, 1)
elif "retainedInvoice?.customerId" not in s: raise SystemExit("Retained invoice payment customer anchor missing")

mp.write_text(s)
checks={
"Room ledger entity":"data class DeletedInvoice" in d,
"versioned Room migration":mn in d,
"invoice-scoped delete":"DELETE FROM sales WHERE invoiceId = :invoiceId" in d,
"history delete action":'Text("حذف", color = Color.Red)' in s,
    "delete action inside expanded details": "if (expanded)" in s and s.find("TextButton(onClick = { deleteInvoiceCandidate = invoiceLines })") > s.find("if (expanded)"),
"confirmation dialog":"حذف برای همیشه" in s,
"customer debt preserved":"deletedInvoices.filter { it.customerId == customer.id }" in s,
"transactional deletion":"db.withTransaction" in s and "db.sales().deleteInvoice(invoiceId)" in s
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit("Permanent invoice delete verification failed")
print("Permanent invoice deletion patch applied.")
