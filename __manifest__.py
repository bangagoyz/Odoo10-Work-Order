{
    'name': 'Booking Order Yogabpp',
    'version': '1.0',
    'summary': 'Booking Order by Yoga Budi Permana Putra 8 Aug 2025',
    'author': 'Yoga',
    'depends': [
        'sale'
    ],
    'data': [
        'data/sequence.xml',
        'views/sale_order_inherit.xml',
        'views/service_team_views.xml',
        'views/work_order_views.xml',
        'report/work_order_printout.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
}