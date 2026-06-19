{
    "name"          : "SL Selection Field",
    "version"       : "1.0",
    "author"        : "Smart-Leaders Team",
    "complexity"    : "complex",
    'summary'       : "Manage sl.selection_field",
    "website"       : "http://www.smart-leaders.net",
    "description"   : """
SL SELECTION FIELDS
==========================

This application enables you to manage Crew Information

You can manage:
---------------
* Domain
* Obolete & resolve
* Active / Deactive


    """,
    "depends"       : [
                                'base', #we need ir.model.data in base
                            ],
    "sequence"      : 7,
    "category"      : "SL",

    'demo'          : [
        # 'demo/remote_company_demo.xml', # we provide demo here.
    
    ],
    'data'          : [
        # NO UNREAL DATA HERE. it is SKU, and SKU is independent project.
        'data/sf/domain/sl.selection_field.csv',
        "security/ir.model.access.csv",
        'views/root.xml',
        'views/selection_field_view.xml',
         
        # 'views/run_once.xml', #rebuild xml
        

    ],

    # 'installable'   : True,
    # 'application'   : False,
    # 'auto_install'  : True,
}
