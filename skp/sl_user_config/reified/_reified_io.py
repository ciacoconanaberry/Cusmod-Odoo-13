UCPREFIX = 'userconf_'

def get_virtual_field_name(record, data_type=None):
    " return the field name based on data-type"
    return UCPREFIX + '%s_%s' % (record.data_type if not data_type else data_type, record.id)

def is_virtual_field(name):
    return name.startswith(UCPREFIX)

def extract_field_type_id(name):
    "return type and id of field_name"
    type_id = name[len(UCPREFIX):]
    (typ, var_id) = type_id.split('_', 1)
    return typ, int(var_id)
    
def extract_field_type_id_value(name, typed_value):
    "return type and id of field_name"
    "and stringify of value"
    data_type, int_id = extract_field_type_id(name)
    #checking type
    if data_type  == 'boolean':
        value = '1' if typed_value == 1 else '0' 
    else:
        value = str(typed_value)
    return data_type, int_id, value
    
def uc_stringify(value, data_type):
    "return string of various type supported by UC"
    # special case bool
    if data_type == 'boolean':
        return '1' if value == True else '0'     
    # baik type integer, float, maupun char akan tetap di convert mjd char/str
    else:
        return str(value)
        
        
def uc_typify(value, data_type):
    """
    return a correct type from given value as data_type
    params:
        @value : string //usually is user_config.value
        @data_type: string. //boolean | integer | float | char
    """
    if value == False:
        return False # <--------- premateur EXIT -------------------
                
    # sometime the value failed on convertion, so we cath here
    try:
        if data_type  == 'boolean':
            return True if int(value) == 1 else False     
            
        elif data_type == 'integer':
            return int(value)
            
        elif data_type == 'float':
            return float(value)
            
        else:
            return str(value)
            
    except Exception as e:
        print(str(e))
        return value 
    
