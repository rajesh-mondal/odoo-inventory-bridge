from odoo import models, fields, api, _
from odoo.exceptions import ValidationError  # <--- Fix 1: Correct import
import requests
import urllib3

# Suppress only the single warning from urllib3 about insecure requests
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class InventoryImport(models.Model):
    _name = 'inventory.import'
    _description = 'Imported Inventory Data'

    name = fields.Char(string='Inventory Title', readonly=True)
    api_token = fields.Char(string='API Token', required=True)
    last_sync = fields.Datetime(string='Last Sync', readonly=True)
    
    item_count = fields.Integer(string='Item Count', readonly=True)
    avg_value = fields.Float(string='Average Value', readonly=True)
    max_value = fields.Float(string='Max Value', readonly=True)
    min_value = fields.Float(string='Min Value', readonly=True)
    popular_tags = fields.Char(string='Popular Tags', readonly=True)

    def action_import_data(self):
        self.ensure_one()
        # Ensure the URL matches your Symfony server. 
        # If Symfony is NOT using SSL, change https to http.
        url = f"http://127.0.0.1:8000/api/inventory/{self.api_token}/stats"
        
        try:
            # Fix 2: added verify=False to bypass self-signed certificate issues
            response = requests.get(url, timeout=10, verify=False) 
            
            if response.status_code == 200:
                data = response.json()
                stats = data.get('stats', {})
                numeric = stats.get('numeric_aggregations', {})
                tags = stats.get('text_aggregations', {}).get('most_popular_tags', [])

                self.write({
                    'name': data.get('inventory_title'),
                    'item_count': data.get('item_count'),
                    'avg_value': numeric.get('average_value'),
                    'max_value': numeric.get('max_value'),
                    'min_value': numeric.get('min_value'),
                    'popular_tags': ", ".join(tags) if tags else "None",
                    'last_sync': fields.Datetime.now(),
                })
            elif response.status_code == 404:
                raise ValidationError(_("Invalid API Token provided."))
            else:
                raise ValidationError(_("Symfony returned error code: %s") % response.status_code)
                
        except Exception as e:
            # Fix 3: Use the correctly imported ValidationError
            raise ValidationError(_("Could not connect to Symfony: %s") % str(e))