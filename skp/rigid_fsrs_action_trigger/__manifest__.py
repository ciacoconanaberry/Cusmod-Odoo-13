# -*- coding: utf-8 -*-
{
    'name': "Rigid FSRS Action Trigger",

    'summary': """
        Action Trigger configuration for Rigid FSRS""",

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'sf', 'rigid_fsrs_config'],

    # always loaded
    'data': [
        'data/sl_selection_field/domain.xml',
        'data/sl_selection_field/members.xml',
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        'wizard/run_wizard_view.xml',
        'data/action_run.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}