from pathlib import Path
import re

main = Path("extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/MainActivity.kt")
db = Path("extracted/modiryar/app/src/main/java/com/mostafaei/modiryar/data/StoreDb.kt")
s = main.read_text()
d = db.read_text()

# Archive customer accounts without deleting rows, preserving invoice/payment history.
m = re.search(r"interface\\s+CustomerDao\\s*\\{", d)
if not m:
    raise SystemExit("CustomerDao interface not found")
if "archiveById" not in d:
    end = d.find("\\n}", m.end())
    if end < 0:
        raise SystemExit("CustomerDao closing brace not found")
    method = """\\n    @Query("UPDATE customers SET name = '__ARCHIVED__:' || name WHERE id = :id AND substr(name, 1, 13) != '__ARCHIVED__:'") suspend fun archiveById(id: Long): Int\\n"""
    d = d[:end] + method + d[end:]
    db.write_text(d)

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("Missing patch anchor: " + label)
    s = s.replace(old, new, 1)

replace_once(
    '            var paymentAmount by remember { mutableStateOf("") }',
    '            var paymentAmount by remember { mutableStateOf("") }\\n            var deleteCustomerCandidate by remember { mutableStateOf<Customer?>(null) }',
    "payment state")
replace_once(
    '            val allCustomers by db.customers().observeAll().collectAsState(initial = emptyList())',
    '            val allCustomers by db.customers().observeAll().collectAsState(initial = emptyList())\\n            val activeCustomers = allCustomers.filterNot { it.name.startsWith("__ARCHIVED__:") }',
    "active customer list")
replace_once('if (allCustomers.isEmpty()) Text("هنوز مشتری ثبت نشده است.")',
             'if (activeCustomers.isEmpty()) Text("هنوز مشتری ثبت نشده است.")', "empty customers")
replace_once('items(allCustomers, key = { it.id }) { customer ->',
             'items(activeCustomers, key = { it.id }) { customer ->', "customer list")
replace_once('allCustomers.none { it.name.equals(cleanName, true) }',
             'activeCustomers.none { it.name.equals(cleanName, true) }', "duplicate check")
replace_once('customers = allCustomers,', 'customers = activeCustomers,', "sales selector")
replace_once(
    'Text("مشتری: ${invoiceCustomer?.name ?: "مشتری حذف‌شده"}  •  پرداخت: ${money(paid)}  •  مانده: ${money((invoiceLines.sumOf { it.total } - paid).coerceAtLeast(0))}", color = Gold, fontSize = 12.sp)',
    'Text("مشتری: ${invoiceCustomer?.name?.removePrefix("__ARCHIVED__:") ?: "مشتری حذف‌شده"}  •  پرداخت: ${money(paid)}  •  مانده: ${money((invoiceLines.sumOf { it.total } - paid).coerceAtLeast(0))}", color = Gold, fontSize = 12.sp)',
    "invoice customer name")

old = '                                                        TextButton(onClick = { paymentInvoiceId = invoiceId; paymentAmount = balance.toString() }) { Text("ثبت دریافت وجه", color = Gold) }'
new = '''                                                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                                            TextButton(onClick = { paymentInvoiceId = invoiceId; paymentAmount = "" }) { Text("پرداخت بخشی", color = Gold) }
                                                            TextButton(onClick = { paymentInvoiceId = invoiceId; paymentAmount = balance.toString() }) { Text("تسویه کامل", color = Gold) }
                                                        }'''
replace_once(old, new, "partial/full payment buttons")

old = '''                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        confirmButton = { TextButton(onClick = { showCustomers = false })'''
new = '''                                                }
                                                if (customerDebt == 0L) {
                                                    TextButton(onClick = { deleteCustomerCandidate = customer }) { Text("حذف حساب مشتری", color = Color.Red) }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        confirmButton = { TextButton(onClick = { showCustomers = false })'''
replace_once(old, new, "settled customer delete action")

dialog = '''                if (deleteCustomerCandidate != null) {
                    val candidate = deleteCustomerCandidate!!
                    AlertDialog(
                        onDismissRequest = { deleteCustomerCandidate = null },
                        title = { Text("حذف حساب مشتری") },
                        text = { Text("حساب مشتری از فهرست فعال حذف می‌شود؛ فاکتورها و پرداخت‌های قبلی برای تاریخچه محفوظ می‌مانند. ادامه می‌دهید؟") },
                        confirmButton = { TextButton(onClick = {
                            lifecycleScope.launch { db.customers().archiveById(candidate.id); deleteCustomerCandidate = null }
                        }) { Text("حذف حساب", color = Color.Red) } },
                        dismissButton = { TextButton(onClick = { deleteCustomerCandidate = null }) { Text("انصراف", color = Gold) } }
                    )
                }

'''
replace_once('                if (showAddCustomer) {', dialog + '                if (showAddCustomer) {', "archive confirmation dialog")

main.write_text(s)
checks = {
    "partial payment button": 'Text("پرداخت بخشی", color = Gold)' in s,
    "full settlement button": 'Text("تسویه کامل", color = Gold)' in s,
    "editable payment amount": "OutlinedTextField(paymentAmount" in s,
    "settled customer archive": "archiveById(candidate.id)" in s,
    "archived accounts hidden": "items(activeCustomers" in s,
    "invoice customer name retained": 'removePrefix("__ARCHIVED__:")' in s,
    "archive DAO method": "archiveById(id: Long)" in d,
}
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("Customer payment/archive patch verification failed")
