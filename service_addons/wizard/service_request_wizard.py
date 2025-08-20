from odoo import models, fields, api
from odoo.exceptions import  ValidationError
import io
import xlsxwriter
import base64




class ServiceRequestReportWizard(models.TransientModel):
    _name = 'service.request.report.wizard'
    _description = 'Service Request Report Wizard'

    date_from = fields.Date(string="Date From",required=True )
    date_to = fields.Date(string="Date To", required=True)
    draft = fields.Boolean(string="Draft")
    assigned = fields.Boolean(string="Assigned")
    in_progress = fields.Boolean(string="In Progress")
    done = fields.Boolean(string="Done")
    cancelled = fields.Boolean(string="Cancelled")
    download_file = fields.Binary(string="Download XLS")
    download_filename = fields.Char(string="Filename")

    @api.constrains('date_from', 'date_to')
    def _check_date_validation(self):
        for record in self:
            if record.date_to < record.date_from:
                raise ValidationError(("Date To must be greater than or equal to Date From."))

    def _prepare_report_data(self):
        """ Common function to prepare filtered data """
        domain = [('request_date', '>=', self.date_from), ('request_date', '<=', self.date_to)]

        states = []
        if self.draft:
            states.append('draft')
        if self.assigned:
            states.append('assigned')
        if self.in_progress:
            states.append('in_progress')
        if self.done:
            states.append('done')
        if self.cancelled:
            states.append('cancelled')

        if states:
            domain.append(('state', 'in', states))

        records = self.env['service.request'].search(domain)
        if not records:
            raise ValidationError(("Data not found!!!."))
        return records

    def get_pdf_report(self):
        self.ensure_one()
        report_url = f"/report/pdf/service_addons.service_request_report_action/{self.id}"
        return {
            'type': 'ir.actions.act_url',
            'url': report_url,
            'target': 'new',  # open in new tab
        }

    def get_xls_report(self):
        records = self._prepare_report_data()
        if not records:
            raise ValidationError(("Data not found!!!."))
        self.ensure_one()
        url = f"/report/xlsx/service_request?date_from={self.date_from}&date_to={self.date_to}"
        if self.draft:
            url += "&draft=1"
        if self.assigned:
            url += "&assigned=1"
        if self.in_progress:
            url += "&in_progress=1"
        if self.done:
            url += "&done=1"
        if self.cancelled:
            url += "&cancelled=1"

        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'new',
        }
