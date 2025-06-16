from odoo import models, fields, api

class HmsDoctor(models.Model):
    _name = 'hms.doctor'
    _description = 'Hospital Doctor'

    first_name = fields.Char(string="First Name", required=True)
    last_name = fields.Char(string="Last Name", required=True)
    image = fields.Image(string="Image")
    department_id = fields.Many2one('hms.department', string="Department")
    patient_ids = fields.Many2many('hms.patient', string="Patients")

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.first_name} {record.last_name}"
            result.append((record.id, name))
        return result

    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        args = args or []
        domain = []
        if name:
            domain = ['|', '|',
                     ('first_name', operator, name),
                     ('last_name', operator, name),
                     ('first_name', operator, name) + ('last_name', operator, name)]
        return self.search(domain + args, limit=limit).name_get() 