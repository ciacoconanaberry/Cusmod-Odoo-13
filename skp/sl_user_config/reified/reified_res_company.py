from odoo import  models, fields, api
from itertools import repeat
from odoo.exceptions import UserError
from lxml import etree
from lxml.builder import E
from odoo.tools.translate import _

from ._reified_io import UCPREFIX, get_virtual_field_name, is_virtual_field, extract_field_type_id, uc_stringify, uc_typify
UC_COVERAGE = UCPREFIX+'coverage' #variables coverage per company, presented by progressbar



class user_config_company(models.Model):
    _inherit = "res.company"
    _description = "User Config Based on Company - View" 
    
    ## Dummy Field
    ## variable_id = fields.Char('Variables', size=16) 
    ## child_ids is used as dummy field.
#     
#     
    #def fields_get(self, cr, uid, allfields=None, context=None, write_access=True, attributes=None):
        #"""
            #this function is going crazy while to avoid circular/stackoverflow
            #because we want to provide the virtual fields only when needed.
        #"""
        #res = super(user_config_company, self).fields_get(cr, uid, allfields, context, write_access, attributes)
        #context = context or {}
#         
        ## print 'user_config_company.context== '*20, context
        ## got  {'check_view_ids': [243]}
#         
        #reified = False
        #if 'check_view_ids' in context:
            #xmlid = 'sl_user_config.user_config_per_company_view'
            #(res_model, res_id) = self.pool['ir.model.data'].xmlid_to_res_model_res_id(cr, uid, xmlid)
            #reified = res_id in context['check_view_ids']
#         
        #if reified or context.get('user_config_mode', False):
            #master_var_obj = self.pool.get('user_config.variable')
            #var_ids = master_var_obj.search(cr, uid, [], context={})
#             
            #res[UC_COVERAGE] = {
                #'type': 'float',
                #'string': 'Coverage',
                #'readonly': True,
                #'exportable': True,
                #'selectable': True,
            #}
            #for gs in master_var_obj.browse(cr, uid, var_ids):
                #field_name = get_virtual_field_name(gs)
                #res[field_name] = {
                    #'type': str(gs.data_type),
                    #'string': str(gs.name),
                    #'exportable': True,
                    #'selectable': True,
                #}
                #if gs.keterangan:
                    #res[field_name]['help'] = str(gs.keterangan)
#                 
                #if gs.field_attr:
                    #field_attr = eval(gs.field_attr)
                    #for key in field_attr:
                        #res[get_virtual_field_name(gs)][key] = field_attr[key]
#             
        #return res
#     
#     
#     
    #def create(self, cr, uid, vals, context=None):
        #list_real_values = {field_name:vals[field_name] for field_name in vals.keys() if not is_virtual_field(field_name)}
        #id_comp = super(user_config_company, self).create(cr, uid, list_real_values, context)
        #context = dict(context or {})
#         
        #print('res.company.(reifying) create. context=', context)
        ## return #DEBUG
        ## if context.has_key('user_config_mode') and context['user_config_mode']:
        #virtual_vals = {field_name:vals[field_name] for field_name in vals.keys() if is_virtual_field(field_name)}
#         
        #user_conf_obj = self.pool.get('user_config')
#         
        #field_def = {} #container
        #for field_name in virtual_vals.keys():
            #typ, var_id = extract_field_type_id(field_name)
            #field_def[field_name] = (typ, var_id)
#         
        ## tambahkan user_config utk company yg baru saja ditambahkan, value based on default di master variable
        #uc_var_obj = self.pool.get('user_config.variable')
        #ids_var = uc_var_obj.search(cr, uid, [('active', '=', True)])
        #for id_var in ids_var: #per uc.variable row
            #var_obj = uc_var_obj.browse(cr, uid, id_var)
            #var_name = var_obj.name
#             
            ## bila field_name dari user config ada yg di set oleh user sebelum create 
            #if var_name in vals and var_name in field_def: #may never happends due create company is disabled. safety only
                #data_type = field_def[var_name][0]
                #uc_value = uc_stringify(vals[var_name], data_type)
            ## bila field_name dari user config TIDAK ADA yg di set oleh user sebelum create, maka SET value dgn Default Value
            #else:
                #uc_value = str(var_obj.def_value)
#             
            ## user_conf_obj.create(cr, uid, {'var_id':id_var, 'company_id':id_comp, 'value':uc_value})
            ##new dict
            #vals2 = {'value': uc_value }
            ## write or create?
            #ids_user_conf = user_conf_obj.search(cr, uid, [('var_id', '=', id_var), ('company_id', '=', id_comp)], context={'active_test':False})
            #if ids_user_conf:
                ##write data ke tabel user_config
                #user_conf_obj.write(cr, uid, ids_user_conf, vals2) #write multi companies
            #else:
                ## create 
                #vals2['var_id'] = id_var
                #vals2['company_id'] = id_comp
                #user_conf_obj.create(cr, uid, vals2)
#             
        ## update XML view 
        #if not context.get('install_mode', False): # do not update xml on install DEMO.xml, we will update all in the end of install.            
            #uc_var_obj._update_variable_user_config_view(cr, uid, context= context)
        #return id_comp
#         
# 
    #def write(self, cr, uid, ids, vals, context=None):
        #real_vals = {field_name:vals[field_name] for field_name in vals.keys() if not is_virtual_field(field_name)} #safety
        #res =  super(user_config_company, self).write(cr, uid, ids, real_vals, context) 
        #context = dict(context or {})
        #if context.get('user_config_mode', False) != True:
            #return res # <---------- premateur EXIT ---------------
#         
        ## kalau context['user_config_mode'] = True
        ## else:
        #virtual_vals = {field_name:vals[field_name] for field_name in vals.keys() if is_virtual_field(field_name)}            
        #user_conf_obj = self.pool.get('user_config')
#         
        ## write user config / reified field
        #for field_name in virtual_vals.keys():
            #typ, var_id = extract_field_type_id(field_name)
            ##new dict
            #vals2 = {'value': uc_stringify(virtual_vals[field_name], typ) }
            ## write or create?
            #ids_user_conf = user_conf_obj.search(cr, uid, [('var_id', '=', var_id), ('company_id', 'in', ids)])
            #if ids_user_conf:
                ##write data ke tabel user_config
                #user_conf_obj.write(cr, uid, ids_user_conf, vals2) #write multi companies
            #else:
                ## create per each company. (safety)
                #vals2['var_id'] = var_id
                #for company_id in ids:
                    #vals2['company_id'] = company_id
                    #user_conf_obj.create(cr, uid, vals2)
#     
        #self.pool['ir.values'].clear_caches()
        #return  res
# 
# 
    #def read(self, cr, uid, ids, fields=None, context=None, load='_classic_read'):
        #context = context or {}
        #fields1 = fields or self.fields_get(cr, uid, context=context).keys() #safety. sometime `read` has empty `fields` which means all fields
#         
        #list_real_fields = [name for name in fields1 if not is_virtual_field(name)]
        #result = super(user_config_company, self).read(cr, uid, ids, list_real_fields, context=context, load=load)
#         
#         
        ## post-process result to add reified  fields
        #if not context.get('user_config_mode', False):
            #return result # <-------------- premateur EXIT ---------------------------------------------------
#             
        #def vars_by_central_only():
            #vars = {}
            #cr.execute('''SELECT central_only, COUNT(*) 
                #FROM user_config_variable
                #WHERE active = True
                #GROUP BY central_only''')
            #for row in cr.fetchall():
                #vars[ row[0] ] = row[1]
            #return vars # got {False:28, True:2}
#             
        #def uc_per_company(company_id):
            #uc = {}
            #cr.execute('''SELECT 
                    #v.central_only,
                    #--count(DISTINCT v.id) as v, 
                    #count(DISTINCT uc.id) as uc
                #FROM user_config_variable v
                #INNER JOIN user_config uc on uc.var_id = v.id 
                #WHERE v.active = True AND uc.company_id = %s
                #GROUP BY uc.company_id, v.central_only''', (company_id,) )
            #for row in cr.fetchall():
                #uc[ row[0] ] = row[1]
            #return uc # got {False:25, True:2}
#             
        #list_uc_fields   = [name for name in fields1 if is_virtual_field(name)]
        #if list_uc_fields: #something really to read?
            #list_uc_fields.remove(UC_COVERAGE) # exclude this progressbar field for later iteration
            #vars_TF = vars_by_central_only() # {true,false}
#             
            ##field_def = {key, {typ, id [ extract_field_type_id(key)} for key in list_uc_fields}
            #field_def = {}
            #for field_name in list_uc_fields:
                #typ, var_id = extract_field_type_id(field_name)
                #field_def[field_name] = (typ, var_id) #{'type':typ, 'id' : id}
#                 
            #user_conf_obj = self.pool.get('user_config')
            #for i, res in enumerate(result):
                #company_id = res['id']
#                 
                ##coverage
                #uc_TF = uc_per_company(company_id) # {true,false}
                #var = vars_TF.get(False, 0) # non central
                #uc = uc_TF.get(False, 0) # non central
                #if company_id == 1:
                    #var = var + vars_TF.get(True, 0) # central
                    #uc = uc + uc_TF.get(True, 0) # central
                #result[i][UC_COVERAGE] = float(uc) / float (var) * 100.0
#                 
#                 
                #for uc_field in list_uc_fields:
                    #(typ, var_id) = field_def[uc_field]
                    #id_user_conf = user_conf_obj.search(cr, uid, [('var_id', '=', var_id), ('company_id', '=', company_id)], context={'active_test':False}) #show all, even active==False
                    #if id_user_conf:
                        ##result[i][uc_field] = 
                        #val = user_conf_obj.browse(cr, uid, id_user_conf[0]).value
                        ## if not val :
                            ## val = False
                        ## elif typ == 'boolean':
                            ## val = True if int(val) == 1 else False 
                        ## elif typ == 'integer':
                            ## val = int(val)
                        ## elif typ == 'float':
                            ## val = float(val)
                        ## else:
                            ## pass
#                         
                        ## result[i][uc_field] = val
                        #result[i][uc_field] = uc_typify(val, typ)
#                         
        #return result


    def _update_company_user_config_view(self, ctx=None, **kwargs):
        "Show all user_config.VARIABLE's value of one company in a formview"
        # the view with id 'sl_core.user_conf_comp_variable_view' inherits the user_config_comp form view,
        # and introduces the reified group fields
        # we have to try-catch this, because at first init the view does not exist
        # but we are already creating some basic user_config
        context_raw = ctx or kwargs.get('context') or self.env.context
        context = dict(context_raw)

        context.pop('user_config_mode', None)

        view = self.env.ref('sl_user_config.user_config_per_company_view', raise_if_not_found=False) #, context=context)
        if view and view.exists() and view._name == 'ir.ui.view':
            xml1, xml2 = [], []
            
            # UC_COVERAGE
            xml1.append(E.field(name=UC_COVERAGE, widget='progressbar', nolabel='1') )
            
            # get domain/section from variables
            model = self.env['user_config.variable']
            
            current_module = None
            current_section = None
            xml_module = []
            xml_section = []
            
            def push_module():
                xml1.append(E.separator(string= "%s: %s" % (model._fields['module'].string, current_module), colspan='2'))
                xml1.append(E.notebook(*(xml_module)))
            def push_section():
                # xml_module.append(E.page(*(xml_section), string=current_section})) # string is maybe a keyword, eltree was not happy
                xml_module.append(E.page(E.group(*(xml_section), col='2'), string=current_section ))
                
            ids = model.search([('active', '=', True)], order='module, section, name')
            for me in ids:
                # module name
                module = me.module
                if module != current_module:
                    # push the previous to parent
                    if xml_module: # not empty?
                        # xml1.append(E.separator(string= "%s: %s" % (self._fields['module'].string, current_module), colspan='2'))
                        # xml1.append(E.notebook(*(xml_module)))
                        push_module()
                        xml_module = [] #reset
                    current_module = module
                    
                section = me.section
                if section != current_section:
                    # push the previous to parent
                    if xml_section: # not empty?
                        # xml_module.append(E.separator(string= "%s: %s" % (self._fields['module'].string, current_module), colspan='2'))
                        push_section()
                        # xml_module.append(E.page(*(xml_section), string= current_section}))
                        xml_section = [] #reset
                    current_section = section
                    xml_section.append(E.h2("[%s]" % str(section), colspan='2', **{'class':'text-muted'}))
                    # xml1.append(E.newline())
                    
                attrs = {}
                field_name = get_virtual_field_name(me)
                # xml1.append(E.field(name=field_name, **attrs))
                
                xml_section.append(E.label( {'for': field_name }) ) #'string' : uc_variable.name
                variant = [] #container for var+keterangan of one variable
                if me.data_type != 'boolean':
                    attrs['class'] = 'oe_inline'
                variant.append(E.field(name=field_name, **attrs))
                variant.append(E.span(me.keterangan or "", **{'class':'text-muted', 'style':'display:inline-block; padding:0 10px; max-width: calc(100% - 40px);'}))
                xml_section.append(E.span(*(variant)))
           
            #maybe some uc.var aren't yet pushed to xml1, make sure them!
            if xml_section: # not empty?
                push_section()
            if xml_module: # not empty?
                push_module()
                
            xml = E.field(E.group(*(xml1), col="2", colspan="4"), name="child_ids", position="replace")
            xml_content = etree.tostring(xml, pretty_print=True, xml_declaration=True, encoding="utf-8")
            view.with_context(lang=None).write({'arch': xml_content})
        return True    
    






