from odoo import SUPERUSER_ID
# from openerp.osv import osv, fields
from odoo import  models, fields, api
from lxml import etree
from lxml.builder import E
from odoo.tools.translate import _
from ._reified_io import get_virtual_field_name, is_virtual_field, extract_field_type_id, extract_field_type_id_value, uc_typify

class user_config_master_view(models.Model):
    """this is part of class which do:
    rebuild XML (add new virtual fields into the form/list/tree view)
    """
    _inherit = 'user_config.variable'


    @api.model
    def create(self, vals):
        # context = dict(context or {})
        # print 'user_config.variable.(reifying) create. context=', context
        # > context= {'install_mode': True, '_import_current_module': u'sl_user_config'}
        # print 'user_config.variable VALS=',vals
        real_vals = {field_name:vals[field_name] for field_name in vals.keys() if not is_virtual_field(field_name)}        
        res = super(user_config_master_view, self).create(real_vals)
        
        # update XML view 
        if real_vals and not self._context.get('install_mode', False): # do not update xml on install DEMO.xml, we will update all in the end of install.
            self.env['res.company']._update_company_user_config_view()
        
        # tambahkan variabel dan company ke dalam tabel user_config, value = def_value
        user_conf_o = self.env['user_config']
        for company in self.env['res.company'].with_context(active_test=False).search( [] ): #show all, even when active==False
            # DON'T USE `vals` here, because they aren't validated. 
            # `vals` shall be processed by uc.variable first, and that was done above
            # and we need the actual values. So, we use `res` instead.
            val2 = {'company_id':company.id, 'var_id':res.id, 'value': res.def_value}
            user_conf_o.create(val2)

        # ir_values.get_actions() depends on action records
        # self.pool['ir.values'].clear_caches()        
        return res


    def write(self, vals):
        # print 'user_config.variable.(reifying) write. context=', context
        # > context= {'install_mode': True, '_import_current_module': u'sl_user_config'}
        # print 'user_config.variable VALS=',vals

        list_real_vals = {field_name:vals[field_name] for field_name in vals.keys() if not is_virtual_field(field_name)}
    
        res = super(user_config_master_view, self).write(list_real_vals)
        if list_real_vals:
            #its brutal force due we don't care whatever change
            # in future, we may only update xml in fields: active, default, name
            self.env['res.company']._update_company_user_config_view(context={})
            
        # ir_values.get_actions() depends on action records
        # self.pool['ir.values'].clear_caches()
        
        list_virtual_vals = {field_name:vals[field_name] for field_name in vals.keys() if is_virtual_field(field_name)}
        if list_virtual_vals: #something really to write to uc?
            companies = self.env['res.company']
            user_config = self.env['user_config']
            company_ids = []
            field_def = {}
            for field_name, typed_value in list_virtual_vals.iteritems() : # 1field = 1company
                data_type, co_id, value = extract_field_type_id_value(field_name, typed_value)
                val2 = {'value':value}
                    
                # write or create?
                ids_user_conf = user_config.search([('company_id', '=', co_id), ('var_id', 'in', self.ids)])
                if ids_user_conf:
                    ids_user_conf.write(val2) #all ids at glance
                else:
                    # create per each variable. (safety)
                    for id in self.ids:
                        val2.update({'company_id' : co_id, 'var_id' :id})
                        user_config.create(val2) # one by one
                        
        return res

        
    def unlink(self, context=None):
        context = dict(context or {})
        res = super(user_config_master_view, self).unlink()
        # update XML view 
        if not context.get('install_mode', False): # do not update xml on install DEMO.xml, we will update all in the end of install.                    
            self.env['res.company']._update_company_user_config_view(context)

        # ir_values.get_actions() depends on action records
        # self.pool['ir.values'].clear_caches()
        return res


    def read(self, fields=None, load='_classic_read', context=None):
        fields1 = fields or self.fields_get(context=context).keys()
        
        list_real_fields = [name for name in fields1 if not is_virtual_field(name)]
        result = super(user_config_master_view, self).read(list_real_fields, load=load)
                                     
        return result


        

    
    def fields_get(self, allfields=None, context=None, write_access=True, attributes=None):
        """
            this function is going crazy while to avoid circular/stackoverflow
            because we want to provide the virtual fields only when needed.
        """
        #res = super(user_config_master_view, self).fields_get(allfields, context, write_access, attributes)
        res = super(user_config_master_view, self).fields_get(allfields, attributes)
        context = context or {}
        
        # print 'user_config_master_view.context== '*20, context
        # got  {'check_view_ids': [243]}
        
        reified = False
        if 'check_view_ids' in context:
            xmlid = 'sl_user_config.user_config_per_variable_view'
            (res_model, res_id) = self.env['ir.model.data'].xmlid_to_res_model_res_id(xmlid)
            reified = res_id in context['check_view_ids']
        
        if reified or context.get('user_config_mode', False):
            companies = self.env['res.company']
            var_ids = companies.search([], context={})
            
            #get supported column type 
            data_types = [sel[0] for sel in self._fields['data_type'].selection]
            
            # for gs in master_var_obj.browse(cr, uid, var_ids):
            for company in companies.browse(var_ids): # per company ---------------------
                for data_type in data_types:
                    res[get_virtual_field_name(company, data_type)] = {
                        'type': data_type,
                        'string': str(company.name),
                        # 'help': str(gs.keterangan),
                        'exportable': True,
                        'selectable': True,
                    }
                
                # if gs.field_attr:
                    # field_attr = eval(gs.field_attr)
                    # for key in field_attr:
                        # res[get_virtual_field_name(gs)][key] = field_attr[key]
            
        return res
        

    def _update_variable_user_config_view(self, context={}):
        "Show all companies user_config in one form (one var per form)"
        # the view with id 'sl_core.user_conf_comp_variable_view' inherits the user_config_comp form view,
        # and introduces the reified group fields
        # we have to try-catch this, because at first init the view does not exist
        # but we are already creating some basic user_config
        user_context = dict(context or {})

        view = self.env['ir.model.data'].xmlid_to_object(SUPERUSER_ID, 'sl_user_config.user_config_per_variable_view', context=user_context)
        if view and view.exists() and view._name == 'ir.ui.view':
            xml1, xml2 = [], []
            
            # get domain/section from variables
            model = self.env['res.company']
            # my_context = {'active_test':False} #allowe active=False
            
            var_ids = model.search([], context=user_context)
            
            #get supported type 
            data_types = [sel[0] for sel in self._fields['data_type'].selection]
            
            for company in model.browse(var_ids): # per company ---------------------
                             
                label = None #flag for only one label
                variant = [] #container for all type of one company

                for data_type in data_types:
                    field_name = get_virtual_field_name(company, data_type)
                    if not label:
                        xml1.append(E.label( {'for': field_name }) ) #'string' : company.name
                        label = True
                    attrs = { 'attrs': str({'invisible': [('data_type', '!=', '%s' % data_type)] }) }
                    variant.append(E.field(name=field_name, **attrs))
                    
                xml1.append(E.span(*(variant)))
                
            xml = E.field(E.group(*(xml1), col="2"), name="field_attr", position="replace")
            xml_content = etree.tostring(xml, pretty_print=True, xml_declaration=True, encoding="utf-8")
            view.with_context(context, lang=None).write({'arch': xml_content})
        return True