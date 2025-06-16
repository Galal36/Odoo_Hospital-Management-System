from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re
from datetime import datetime

class HmsPatientLog(models.Model):
    _name = 'hms.patient.log'
    _description = 'Patient Log History'
    _order = 'date desc'  # Show newest logs first

    created_by = fields.Many2one('res.users', string="Created By", default=lambda self: self.env.user)
    date = fields.Datetime(string="Date", default=fields.Datetime.now)
    description = fields.Text(string="Description")
    patient_id = fields.Many2one('hms.patient', string="Patient")

class HmsPatient(models.Model):
    _name = 'hms.patient'
    _description = 'Hospital Patient'
    _rec_name = 'first_name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    first_name = fields.Char(string="First Name", required=True, tracking=True)
    last_name = fields.Char(string="Last Name", required=True, tracking=True)
    birth_date = fields.Date(string="Birth Date")
    history = fields.Html(string="History")
    cr_ratio = fields.Float(string="CR Ratio")
    blood_type = fields.Selection([
        ('a', 'A'),
        ('b', 'B'),
        ('ab', 'AB'),
        ('o', 'O')
    ], string="Blood Type")
    pcr = fields.Boolean(string="PCR")
    image = fields.Image(string="Image")
    address = fields.Text(string="Address")
    age = fields.Integer(string="Age", compute='_compute_age', store=True)
    department_id = fields.Many2one('hms.department', string="Department")
    doctor_ids = fields.Many2many('hms.doctor', string="Doctors")
    state = fields.Selection([
        ('undetermined', 'Undetermined'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('serious', 'Serious')
    ], string="State", default='undetermined', tracking=True)
    email = fields.Char(string="Email", required=True, unique=True, tracking=True)
    related_contact_id = fields.Many2one('res.partner', string="Related Contact",
        help="Link to the contact record in the system")
    log_ids = fields.One2many('hms.patient.log', 'patient_id', string="Log History")
    department_capacity = fields.Integer(related='department_id.capacity', string="Department Capacity", readonly=True)

    @api.onchange('related_contact_id')
    def _onchange_related_contact(self):
        if self.related_contact_id:
            # Update the contact's related_patient_id
            self.related_contact_id.write({'related_patient_id': self.id})
        else:
            # If contact is removed, clear the related_patient_id
            old_contact = self.env['res.partner'].search([('related_patient_id', '=', self.id)])
            if old_contact:
                old_contact.write({'related_patient_id': False})

    @api.constrains('email')
    def _check_email(self):
        for record in self:
            if record.email:
                # Regular expression for email validation
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, record.email):
                    raise ValidationError('Please enter a valid email address')

    @api.depends('birth_date')
    def _compute_age(self):
        for record in self:
            if record.birth_date:
                today = datetime.today()
                record.age = today.year - record.birth_date.year - ((today.month, today.day) < (record.birth_date.month, record.birth_date.day))
            else:
                record.age = 0

    def set_undetermined(self):
        self.state = 'undetermined'
        self.log_ids.create({
            'description': 'State changed to Undetermined',
            'patient_id': self.id
        })

    def set_good(self):
        self.state = 'good'
        self.log_ids.create({
            'description': 'State changed to Good',
            'patient_id': self.id
        })

    def set_fair(self):
        self.state = 'fair'
        self.log_ids.create({
            'description': 'State changed to Fair',
            'patient_id': self.id
        })

    def set_serious(self):
        self.state = 'serious'
        self.log_ids.create({
            'description': 'State changed to Serious',
            'patient_id': self.id
        })

    @api.onchange('age')
    def _onchange_age(self):
        if self.age < 30:
            self.pcr = True
            return {
                'warning': {
                    'title': 'PCR Checked',
                    'message': 'PCR has been automatically checked because age is less than 30'
                }
            }

    @api.onchange('pcr')
    def _onchange_pcr(self):
        if self.pcr:
            self.cr_ratio = 0.0

    @api.constrains('pcr', 'cr_ratio')
    def _check_cr_ratio(self):
        for rec in self:
            if rec.pcr and not rec.cr_ratio:
                raise ValidationError(_("CR Ratio is mandatory when PCR is checked"))

    @api.onchange('department_id')
    def _onchange_department(self):
        if self.department_id:
            self.doctor_ids = [(5, 0, 0)]  # Clear existing doctors
            return {'domain': {'doctor_ids': [('department_id', '=', self.department_id.id)]}}
        else:
            self.doctor_ids = [(5, 0, 0)]  # Clear doctors if no department

    @api.model_create_multi
    def create(self, vals_list):
        # Create patients
        patients = super().create(vals_list)
        # Create initial log for each patient
        for patient in patients:
            self.env['hms.patient.log'].create({
                'patient_id': patient.id,
                'description': f"Patient created with state: {patient.state}"
            })
        return patients

    def write(self, vals):
        if 'state' in vals:
            for rec in self:
                self.env['hms.patient.log'].create({
                    'patient_id': rec.id,
                    'description': f"State changed from {rec.state} to {vals['state']}"
                })
        return super().write(vals)

    def print_report(self):
        return self.env.ref('hms_addon.action_report_patient').report_action(self)