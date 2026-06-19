# -*- coding: utf-8 -*-
{
    'name': "User Config",

    'summary': """
        User Configuration Module""",

    'description': """
        User Configuration Module with company and value fields
    """,

    'author': "My Company",
    'website': "http://www.yourcompany.com",

    'category': 'Tools',
    'version': '0.1',

    'depends': ['base'],

    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],
}