{
    'name': 'Symfony Inventory Bridge',
    'version': '1.0',
    'category': 'Inventory',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',  # This is the "Key" to show the menu
        'views/inventory_view.xml',
    ],
    'installable': True,
    'application': True,
}