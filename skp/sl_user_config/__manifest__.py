{
    "name"          : "SL User_Config",
    "version"       : "1.0",
    "author"        : "Smart-Leaders Team",
    'complexity'    : "easy",
    "website"       : "http://www.smart-leaders.net",
    "depends"       : [
                                'base', #we need res.company 
                            ],
    "sequence"      : 7,
    "category"      : "SL",

    #'demo'          : [
    #    'demo/user_config.variable.csv', # we provide demo here.
    #],
    'data'          : [
        'security/ir.model.access.csv',
        # 'data/user_config.variable.csv', # NO UNREAL DATA HERE. it is SKU, and SKU is independent project.
        # 'views/sl_user_conf_ext_view.xml',
        'views/root.xml',
        'views/user_config_view.xml',
        #'views/res_company_view.xml',
        'views/user_config_master_variable_view.xml',
        'views/user_config_by_variable_view.xml',
           
        ##reified xml:
        # 'reified/res_company_view.xml',
        'reified/reified_variable_view.xml',
        #'views/run_once.xml', #rebuild xml
         
       'wizards/generate_user_conf_company_view.xml', 
    ],

    # 'installable'   : True,
    # 'application'   : False,
    # 'auto_install'  : True,
}
