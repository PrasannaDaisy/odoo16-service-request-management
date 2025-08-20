from odoo import api, models





class DonationCampaignReport(models.AbstractModel):
    _name = 'report.service_addons.service_request_report_template'
    _description = 'Service Request Report'

    def _get_report_values(self, docids, data=None):
        wizard = self.env['service.request.report.wizard'].browse(docids)
        records = wizard._prepare_report_data()
        return {
            'doc_ids': docids,
            'doc_model': 'service.request.report.wizard',
            'docs': wizard,
            'records': records,
        }
