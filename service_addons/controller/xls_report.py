from odoo import http
from odoo.http import request
import io, base64, xlsxwriter


class ReportXlsxController(http.Controller):

    @http.route('/report/xlsx/service_request', type='http', auth='user')
    def service_request_xlsx(self,**kwargs):
        date_from = kwargs.get('date_from')
        date_to = kwargs.get('date_to')

        domain = []
        if date_from and date_to:
            domain += [
                ('request_date', '>=', date_from),
                ('request_date', '<=', date_to)
            ]

        states = []
        if kwargs.get('draft'):
            states.append('draft')
        if kwargs.get('assigned'):
            states.append('assigned')
        if kwargs.get('in_progress'):
            states.append('in_progress')
        if kwargs.get('done'):
            states.append('done')
        if kwargs.get('cancelled'):
            states.append('cancelled')

        if states:
            domain.append(('state', 'in', states))


        records = request.env['service.request'].search(domain)

        # Create XLS
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output,{'in_memory': True})
        sheet = workbook.add_worksheet("Service Requests")

        # Title
        if date_from and date_to:
            if date_from != date_to:
                report_title = f"Service Requests ({date_from} to {date_to})"
            else:
                report_title = f"Service Requests ({date_from})"
        else:
            report_title = "Service Requests"

        title_format = workbook.add_format({'bold': True, 'align': 'center', 'font_size': 14})
        sheet.merge_range(0, 0, 0, 7, report_title, title_format)

        # Column widths and headers
        sheet.set_column('A:A', 5)
        sheet.set_column('B:B', 20)
        sheet.set_column('C:C', 20)
        sheet.set_column('D:D', 12)
        sheet.set_column('E:E', 15)
        sheet.set_column('F:F', 20)
        sheet.set_column('G:G', 12)
        sheet.set_column('H:H', 12)

        headers = ['S.No', 'Request', 'Customer', 'Date', 'Category', 'Assigned To', 'Status', 'Priority']
        header_format = workbook.add_format({'bold': True, 'align': 'center', 'bg_color': '#D3D3D3'})
        for col, header in enumerate(headers):
            sheet.write(1, col, header, header_format)

        # Write data rows
        row_num = 2
        for i, rec in enumerate(records.sorted(key=lambda r: r.name), start=1):
            sheet.write(row_num, 0, i)  # S.No
            sheet.write(row_num, 1, rec.name)
            sheet.write(row_num, 2, rec.customer_id.name)
            sheet.write(row_num, 3, rec.request_date.strftime('%d-%m-%Y') if rec.request_date else '')
            sheet.write(row_num, 4, dict(rec._fields['category'].selection).get(rec.category))
            sheet.write(row_num, 5, rec.assigned_to.name if rec.assigned_to else '')

            # Selection fields as human-readable
            sheet.write(row_num, 6, dict(rec._fields['state'].selection).get(rec.state))
            sheet.write(row_num, 7, dict(rec._fields['priority'].selection).get(rec.priority))
            row_num += 1
        workbook.close()
        output.seek(0)
        file_data = output.read()
        return request.make_response(
            file_data,
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', 'attachment; filename=Service_Requests.xlsx')
            ]
        )
