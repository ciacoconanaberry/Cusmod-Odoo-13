'''
Created on 8 Jul 2011

@author: SuperComputer
'''
from odoo import models, fields, api
from odoo.tools.translate import _
from odoo.addons.sf import selection as sf  # get from __init__.py


class sl_selection_field(models.Model):
    '''
     Andvanced version of pn.selection.field.
     *  "Domain" is now implemented with more configuration selection field
     *  this class supports both multi company (discrimination)   and   global value.
        - if company_id is ommited, then that is global value (used by many company)
        - if company_id is available, then is used only for that company (discrimination)
        - if both are available, then is depending on logic used by (up to) developer; usually company_id will overrides the global one
    @discrimination : is only configurable for row with domain='domain', and is actually applied on it's member
    @company_id : is only configurable for row with domain != 'domain' because currently we only has few time to make it beyond flexible
    @oldies : contains keys that is removed, thus that key will be replaced with row's shortcut
    @modifier: this is command to resolves the supplied name+shortcut while create/write. 
                    So, whenever the shortcut of domain member to be float, fill with: 'SF'.
                    both name and shortcut to be float: 'NF SF'
                    supported combination : Float, Integer, Uppercase, Lowercase
                    Currently, we hardcoded the commands,
                    but, actually we able to provide more flexible eg. SFloat or Spn.do.resolver_method <----- but , isnt it harmful while we use `eval` ?? :(

    '''
    _name = 'sl.selection_field'
    _description = 'smart Selection-Field'

    active = fields.Boolean('Active', default=True)
    name = fields.Char('Name', size=128, required=True, index=True)
    shortcut = fields.Char('Shortcut', size=64, index=True)
    domain = fields.Selection(
        sf._domain_domain, 'Domain', required=True, index=True)
    description = fields.Char('Note / Description', size=255)

    # domain = 'domain' only : --------------------------------------------------------------------------------------------
    modifier = fields.Char('Modifier', size=10,  # N=name, S=shortcut, D=Domain, U=uppercase, L=lowercase, F=float, I=integer
                           help="Separated with space. eg: `SF NF` " "\n" "N=name, S=shortcut, U=uppercase, L=lowercase, F=float, I=integer")
    discrimination = fields.Boolean('Allow Company Discrimination', default=False,
                                    help="If set, domain member may has specific company_id")
    is_discriminated = fields.Boolean(
        # for flip flop in formview
        compute='_compute_is_discriminated', string='Discrimination allowed?')

    # domain <> 'domain' only : --------------------------------------------------------------------------------------------
    company_id = fields.Many2one('res.company', 'Company', required=False, ondelete='cascade', index=True,
                                 help="If set, the binding only applies for this company")
    oldies = fields.Char('Obsolete Shortcuts', size=255,  # obsolete resolve
                         help="List of old shortcuts which will be replaced (deprecated / obsolete) whenever match one of it by this newer `shortcut`. \nSeparated by `|`")

    _sql_constraints = [
        ('selection_field_uniq', 'unique (domain, company_id, shortcut)',
         'A shortcut in single domain must be unique !'),
    ]

    # @api.one
    @api.depends('domain')
    def _compute_is_discriminated(self):
        discriminated = False
        if self.domain != 'domain':
            parent = self.search(
                [('domain', '=', 'domain'), ('shortcut', '=', self.domain)])
            if parent:
                discriminated = parent[0].discrimination
        self.is_discriminated = discriminated

    @api.onchange('name')
    def onchange_name(self):
        if not self.id:
            self.shortcut = self.name

    def copy(self, default=None):
        print('copy() default=', default)
        default = dict(default or {})
        default['shortcut'] = _('%s (copy)') % self.shortcut
        default['name'] = _('%s (copy)') % self.name
        return super(sl_selection_field, self).copy(default)

    @api.model
    def create(self, vals):
        '''avoid error unique, on xml_import '''
        # print 'debug.sf.create vals=',vals
        vals = self.fixup_values(vals)

        must = ['domain', 'shortcut', 'company_id']
        musts = set(must)
        keys = set(vals.keys())

        if musts <= keys:  # Test whether every element in the must is in keys.
            domain = [(f, '=', vals[f]) for f in must]
            ids = self.search(domain)
            if ids:
                # similar approach to SIOD, we take the last, and delete others.
                last = ids[-1]
                rest = ids[:-1]  # non last
                last.write(vals)
                rest.unlink()
                return last
        return super(sl_selection_field, self).create(vals)

    # @api.multi
    def write(self, vals):
        # print 'debug.sf.write(%s) vals=' % str(self.ids),  vals
        ''' validate values before write '''
        vals = self.fixup_values(vals, True)
        return super(sl_selection_field, self).write(vals)

    def fixup_values(self, vals, writing=False):
        ''' 
            return validated vals. 
            maybe error raised, so user has an atempt to manually correct the unresolved auto-correction. 
        '''
        if vals.get('modifier', False):
            vals['modifier'] = vals['modifier'].upper()

        domain_name = vals.get('domain', None)
        if not domain_name and writing:
            domain_name = self.domain

        if not ('company_id' in vals):  # avoid duplicate unique
            vals['company_id'] = None

        if domain_name:
            Domain = self.search(
                [('domain', '=', 'domain'), ('shortcut', '=', domain_name)])
            if Domain.ids:
                modifiers = Domain[0].modifier  # get domain's modifier
                # print 'SF.fixup_values:', modifiers
                if modifiers:  # got 'SF NF'
                    fields_name = {'N': 'name', 'S': 'shortcut'}
                    for modifier in modifiers.split(' '):  # got [SFI, NF]
                        mod = list(modifier)  # got [S,F,I]
                        f = mod.pop(0)  # got S ; mod= [F,I]
                        # would not raise key error, oke.
                        field = fields_name.get(f, None)
                        if not field:
                            continue

                        # empty or False, it is still a string check
                        if not (field in vals) or not vals[field]:
                            continue
                        for m in mod:
                            if m == 'F':
                                vals[field] = float(vals[field])
                            elif m == 'I':
                                vals[field] = int(vals[field])
                            elif m == 'U':
                                vals[field] = vals[field].upper()
                            elif m == 'L':
                                vals[field] = vals[field].lower()
        return vals

    def search0(self, cr, uid, args, offset=0, limit=0, order=None, context=None, count=False):
        if context is None:
            context = {}

        for arg in args:
            new_arg = arg

    def _searchfor_company(self, cr, user, args, offset=0, limit=None, order=None, context=None, count=False, access_rights_uid=None):
        """ ---- copied from models.py
        Private implementation of search() method, allowing specifying the uid to use for the access right check.
        This is useful for example when filling in the selection list for a drop-down and avoiding access rights errors,
        by specifying ``access_rights_uid=1`` to bypass access rights check, but not ir.rules!
        This is ok at the security level because this method is private and not callable through XML-RPC.

        :param access_rights_uid: optional user ID to use when checking access rights
                                  (not for ir.rules, this is only for ir.model.access)
        """
        if context is None:
            context = {}
        self.check_access_rights(cr, access_rights_uid or user, 'read')

        # For transient models, restrict access to the current user, except for the super-user
        if self.is_transient() and self._log_access and user != SUPERUSER_ID:
            args = expression.AND(([('create_uid', '=', user)], args or []))

        query = self._where_calc(cr, user, args, context=context)
        self._apply_ir_rules(cr, user, query, 'read', context=context)
        order_by = self._generate_order_by(
            cr, user, order, query, context=context)
        from_clause, where_clause, where_clause_params = query.get_sql()

        where_str = where_clause and (" WHERE %s" % where_clause) or ''

        if count:
            # Ignore order, limit and offset when just counting, they don't make sense and could
            # hurt performance
            query_str = 'SELECT count(1) FROM ' + from_clause + where_str
            cr.execute(query_str, where_clause_params)
            res = cr.fetchone()
            return res[0]

        limit_str = limit and ' limit %d' % limit or ''
        offset_str = offset and ' offset %d' % offset or ''
        query_str = 'SELECT "%s".id FROM ' % self._table + \
            from_clause + where_str + order_by + limit_str + offset_str
        cr.execute(query_str, where_clause_params)
        res = cr.fetchall()

        # TDE note: with auto_join, we could have several lines about the same result
        # i.e. a lead with several unread messages; we uniquify the result using
        # a fast way to do it while preserving order (http://www.peterbe.com/plog/uniqifiers-benchmark)
        def _uniquify_list(seq):
            seen = set()
            return [x for x in seq if x not in seen and not seen.add(x)]

        return _uniquify_list([x[0] for x in res])
