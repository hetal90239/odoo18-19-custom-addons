{
    "name": "WhatsApp Invoice Sender",
    "version": "18.0.1.0.0",
    "category": "Accounting",
    "summary": "Send customer invoices via WhatsApp API",
    "description": "Send invoice PDF to customer via WhatsApp API endpoint.",
    "author": "Codex",
    "license": "LGPL-3",
    "depends": ["base","account","ram_store"],
    "data": [
        "views/company.xml",
        "views/res_config_settings.xml",
        "views/account_move.xml",
    ],
    "application": False,
    "installable": True,
}
