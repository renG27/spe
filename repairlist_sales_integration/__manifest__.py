{
    'name': 'Repair List - Sales Integration',
    'version': '1.0',
    'summary': 'Integrates the Repair List module with Sales Orders.',
    'author': 'Your Company Name',
    'category': 'Sales/Sales',
    'depends': [
        'sale_management',
        'sales_project_extension', # Modul kita untuk Parent Task
        'repair_list',             # Modul Fase 1 kita
    ],
    'data': [
        'views/sale_order_view.xml',
    ],
    'installable': True,
}