from pathlib import Path

p = Path('extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/MainActivity.kt')
s = p.read_text()

old = '''                        val invoiceId = System.currentTimeMillis()
                        val invoiceSoldAt = invoiceId'''
new = '''                        // A customer's future credit purchases are appended to their latest active invoice.
                        // Cash sales still receive a fresh invoice, and deleted invoices are not reused
                        // because their sales rows have already been removed.
                        val invoiceId = if (selectedCustomerId == null) {
                            System.currentTimeMillis()
                        } else {
                            db.sales().getAll()
                                .filter { it.customerId == selectedCustomerId }
                                .maxByOrNull { it.soldAt }
                                ?.let { if (it.invoiceId == 0L) it.id else it.invoiceId }
                                ?: System.currentTimeMillis()
                        }
                        val invoiceSoldAt = System.currentTimeMillis()'''

if old not in s:
    raise SystemExit('Could not find the exact invoice creation block; no source was changed')
s = s.replace(old, new, 1)


# Add a clear horizontal separator between invoice cards in sales history.
history_anchor = '''                                      items(invoiceGroups, key = { group -> group.first().id }) { invoiceLines ->
                                          val first = invoiceLines.first()
                                          val invoiceId = if (first.invoiceId == 0L) first.id else first.invoiceId
                                          var expanded by remember(invoiceId) { mutableStateOf(false) }
                                          Card(colors = CardDefaults.cardColors(containerColor = Color(0xFF292929))) {'''
history_replacement = '''                                      itemsIndexed(invoiceGroups, key = { _, group -> group.first().id }) { index, invoiceLines ->
                                          val first = invoiceLines.first()
                                          val invoiceId = if (first.invoiceId == 0L) first.id else first.invoiceId
                                          var expanded by remember(invoiceId) { mutableStateOf(false) }
                                          if (index > 0) {
                                              Divider(color = Color(0xFF777777), thickness = 1.dp, modifier = Modifier.padding(vertical = 5.dp))
                                          }
                                          Card(colors = CardDefaults.cardColors(containerColor = Color(0xFF292929))) {'''
if history_anchor not in s:
    raise SystemExit('Sales invoice history list anchor not found')
s = s.replace(history_anchor, history_replacement, 1)

checks = {
    'credit sales reuse the latest invoice for the same customer':
        'db.sales().getAll()' in s and '.filter { it.customerId == selectedCustomerId }' in s and 'maxByOrNull { it.soldAt }' in s,
    'cash sales still create a new invoice':
        'if (selectedCustomerId == null) {\n                            System.currentTimeMillis()' in s,
    'existing invoice ID is preserved':
        'if (it.invoiceId == 0L) it.id else it.invoiceId' in s,
    'new invoice is created when customer has no active sales':
        '?: System.currentTimeMillis()' in s,
    'all added lines use the selected shared invoice ID':
        'invoiceId=invoiceId,customerId=selectedCustomerId' in s,
    'stock decrement remains in the transaction':
        'db.withTransaction {' in s and 'dao.sell(p.id,line.quantity)==0' in s,
    'invoice history has a visible separator between groups':
        'itemsIndexed(invoiceGroups' in s and 'if (index > 0)' in s and 'Divider(color = Color(0xFF777777), thickness = 1.dp' in s,
}
for label, ok in checks.items():
    print(('PASS' if ok else 'FAIL') + ': ' + label)
if not all(checks.values()):
    raise SystemExit('Customer invoice append verification failed')

p.write_text(s)
out = Path('extracted/kalaplus-customer-invoice-source')
out.mkdir(exist_ok=True)
(out / 'MainActivity.kt').write_text(s)
print('Customer credit purchases now append to one continuing invoice.')
