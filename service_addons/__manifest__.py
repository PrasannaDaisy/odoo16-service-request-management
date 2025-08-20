{
    'name': 'Service Request Management',
    'author': 'Service Request Management',
    'version': '1.0',
    'summary': 'Manage customer service requests with workflow, security, and dashboard',
    'sequence': 10,
    'description': """
        This is a Manage customer service requests
    """,
    'category': 'Services/Helpdesk',
    'images': [],
    'depends': ['base','mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'data/mail_template.xml',
        'views/service_request.xml',
        'views/dashboard.xml',
        'views/menus.xml',
        'wizard/service_request_wizard_views.xml',
        'report/service_request_template.xml',

    ],
    'demo': [
    ],
    'installable': True,
    'application': True,
    'assets': {
    },
    'license': 'LGPL-3',
}