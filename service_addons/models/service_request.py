from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class ServiceRequest(models.Model):
    _name = 'service.request'
    _description = 'Service Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, request_date desc, id desc'

    name = fields.Char(string='Request #', required=True, copy=False, readonly=True,
                       default=lambda self: _('New'), tracking=True)
    customer_id = fields.Many2one('res.partner', string='Customer', required=True, tracking=True)
    request_date = fields.Date(string='Request Date', default=fields.Date.context_today, tracking=True)

    category = fields.Selection([
        ('repair', 'Repair'),
        ('installation', 'Installation'),
        ('complaint', 'Complaint'),
    ], string='Category', default='repair', tracking=True)

    description = fields.Text(string='Description')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)

    assigned_to = fields.Many2one('res.users', string='Assigned To', tracking=True)

    # Priority labels as requested: low/medium/high
    priority = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ], string='Priority', default='low', tracking=True)

    count_records = fields.Integer(string="Count", compute="_compute_count", store=True)
    sequence = fields.Integer(string="Sequence", default=10)

    @api.depends('name')
    def _compute_count(self):
        for rec in self:
            rec.count_records = 1

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals.get('name') == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('service.request') or _('New')
        return super().create(vals_list)

    # Actions / Transitions
    def action_assign(self):
        for rec in self:
            if not self.env.user.has_group('service_addons.group_service_manager'):
                raise UserError(_('Only a Service Manager can assign requests.'))
            if not rec.assigned_to:
                raise ValidationError(_('Please set “Assigned To” before moving to Assigned.'))
            rec.state = 'assigned'
            template = self.env.ref('service_addons.mail_template_service_assigned')
            if template:
                template.send_mail(rec.id, force_send=True , email_values={'email_to': rec.assigned_to.partner_id.email})

    def action_start(self):
        for rec in self:
            if rec.state not in ('draft', 'assigned'):
                raise UserError(_('Can only start a Draft/Assigned request.'))
            if  not rec.assigned_to:
                raise ValidationError(_('Cannot start request: it is not assigned yet.'))
            rec.state = 'in_progress'

    def action_done(self):
        for rec in self:
            if  not rec.assigned_to:
                raise ValidationError(_('Cannot done request: it is not assigned yet.'))
            rec.state = 'done'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancelled'

    def action_reset_to_draft(self):
        for rec in self:
            rec.state = 'draft'

    def unlink(self):
        for rec in self:
            if rec.state not in ('draft', 'cancelled'):
                raise UserError(_('You can only delete requests in Draft or Cancelled state.'))
        return super().unlink()
