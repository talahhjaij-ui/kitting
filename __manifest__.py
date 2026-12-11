{
    'name': 'Kitting',
    'version': '20.0.1.0.0',
    'category': 'Kitting',
    'summary': 'Build a kit from component products and approve it',
    'description': """
Kitting
=======
A small Odoo 20 application used to explain a custom module:

* a kit with name, state, validity date, tags, image, quantity, price and a responsible user
* component lines (product, quantity, price copied from the product, line total)
* a kit total computed from the line totals
* Confirm, Approve, Done and Reject
* Reject opens a wizard, posts the reason on the chatter and schedules an activity
* a smart button lists other kits that use the same products
    """,
    'author': 'Talah Hjaij',
    'website': 'https://www.linkedin.com/in/talah-hjaij',
    'license': 'LGPL-3',
    'depends': ['mail', 'product'],
    'data': [
        'security/kitting_security.xml',
        'security/ir.access.csv',
        'data/kitting_data.xml',
        'wizard/kitting_reject_views.xml',
        'views/kitting_views.xml',
    ],
    'installable': True,
    'application': True,
}
