# import logging
#
# import requests
#
# from odoo import _, api, fields, models
# from odoo.exceptions import UserError
#
# _logger = logging.getLogger(__name__)
#
#
# class ResConfigSettings(models.TransientModel):
#     _inherit = "res.config.settings"
#
#     whatsapp_endpoint_url = fields.Char(
#         string="WhatsApp API Endpoint",
#         config_parameter="whatsapp_invoice_sender.endpoint_url",
#         help="Endpoint for sending files, e.g. https://host/send/file",
#     )
#     whatsapp_basic_auth = fields.Char(
#         string="WhatsApp Basic Auth Header",
#         config_parameter="whatsapp_invoice_sender.basic_auth",
#         help="Full Authorization header value, e.g. Basic abc123",
#     )
#     whatsapp_default_caption = fields.Char(
#         string="Default Caption",
#         config_parameter="whatsapp_invoice_sender.default_caption",
#         default="Invoice",
#     )
#     whatsapp_is_forwarded = fields.Boolean(
#         string="Is Forwarded",
#         config_parameter="whatsapp_invoice_sender.is_forwarded",
#         default=False,
#     )
#     whatsapp_report_name = fields.Char(
#         string="Invoice Report Name",
#         config_parameter="whatsapp_invoice_sender.report_name",
#         default="ram_store.estimate_report_template",
#         help="Technical report_name for the PDF",
#     )
#     whatsapp_device_id = fields.Char(
#         string="X-Device-Id",
#         config_parameter="whatsapp_invoice_sender.device_id",
#         help="Device ID for the WhatsApp API header",
#     )
#
#
# class AccountMove(models.Model):
#     _inherit = "account.move"
#
#     def action_send_whatsapp_invoice(self):
#         for move in self:
#             if move.move_type not in ("out_invoice", "out_refund"):
#                 raise UserError(_("WhatsApp sending is only for customer invoices/credit notes."))
#             if move.state != "posted":
#                 raise UserError(_("Please post the invoice before sending."))
#
#             config = move._get_whatsapp_config()
#             phone = move._get_whatsapp_phone()
#
#             pdf_content, filename = move._get_invoice_pdf(config)
#             caption = move._get_whatsapp_caption(config)
#
#             headers = {
#                 "Authorization": config["basic_auth"],
#                 "X-Device-Id": config["device_id"],
#             }
#             data = {
#                 "phone": phone,
#                 "caption": caption,
#                 "is_forwarded": "true" if config["is_forwarded"] else "false",
#             }
#             files = {
#                 "file": (filename, pdf_content, "application/pdf"),
#             }
#
#             try:
#                 response = requests.post(
#                     config["endpoint_url"],
#                     headers=headers,
#                     data=data,
#                     files=files,
#                     timeout=30,
#                 )
#             except Exception as exc:
#                 _logger.exception("WhatsApp API request failed")
#                 raise UserError(_("WhatsApp API request failed: %s") % exc) from exc
#
#             if response.status_code >= 300:
#                 _logger.error("WhatsApp API error %s: %s", response.status_code, response.text)
#                 raise UserError(
#                     _("WhatsApp API error %s: %s")
#                     % (response.status_code, response.text or _("No response body"))
#                 )
#
#             move.message_post(
#                 body=_("Invoice sent via WhatsApp to %s.") % phone,
#                 message_type="comment",
#             )
#
#         return {
#             'effect': {
#                 'fadeout': 'slow',
#                 'message': 'Invoice sent successfully!',
#                 'type': 'rainbow_man',
#             },
#             'type': 'ir.actions.client',
#             'tag': 'display_notification',
#             'params': {
#                 'title': _('Success'),
#                 'message': _('Invoice sent via WhatsApp successfully!'),
#                 'type': 'success',
#                 'sticky': False,
#             }
#         }
#
#     def _get_whatsapp_config(self):
#         self.ensure_one()
#         params = self.env["ir.config_parameter"].sudo()
#         endpoint_url = params.get_param("whatsapp_invoice_sender.endpoint_url")
#         basic_auth = params.get_param("whatsapp_invoice_sender.basic_auth")
#         default_caption = params.get_param("whatsapp_invoice_sender.default_caption") or "Invoice"
#         report_name = params.get_param("whatsapp_invoice_sender.report_name") or "ram_store.estimate_report_template"
#         is_forwarded = params.get_param("whatsapp_invoice_sender.is_forwarded")
#         device_id = params.get_param("whatsapp_invoice_sender.device_id")
#
#         if not endpoint_url:
#             raise UserError(_("WhatsApp endpoint URL is not configured."))
#         if not basic_auth:
#             raise UserError(_("WhatsApp Basic Auth header is not configured."))
#
#         return {
#             "endpoint_url": endpoint_url.strip(),
#             "basic_auth": basic_auth.strip(),
#             "default_caption": default_caption,
#             "report_name": report_name.strip(),
#             "is_forwarded": is_forwarded in ("1", "true", "True", True),
#             "device_id": device_id.strip() if device_id else "",
#         }
#
#     def _get_whatsapp_phone(self):
#         self.ensure_one()
#         phone = self.partner_id.mobile or self.partner_id.phone
#         if not phone:
#             raise UserError(_("Customer phone/mobile is missing."))
#         return phone.replace(" ", "")
#
#     def _get_invoice_pdf(self, config):
#         self.ensure_one()
#         report_name = "ram_store.estimate_report_template"
#         report_action = self.env["ir.actions.report"].search(
#             [("report_name", "=", report_name)], limit=1
#         )
#         if not report_action:
#             raise UserError(_("Invoice PDF report is not available: %s") % report_name)
#
#         data = None
#         if report_name == 'ram_store.estimate_report_template':
#             data = {'doc_types': ['original_copy']}
#
#         pdf_content, _ = self.env["ir.actions.report"]._render_qweb_pdf(
#             report_action.report_name, self.id, data=data
#         )
#         filename = "%s.pdf" % (self.name or "invoice")
#         return pdf_content, filename
#
#     def _get_whatsapp_caption(self, config):
#         self.ensure_one()
#         default_caption = config.get("default_caption") or "Invoice"
#         return "%s %s" % (default_caption, self.name or "")

import logging

import requests


from odoo import _, api, fields, models
from odoo.exceptions import UserError
from pdf2image import convert_from_bytes
from io import BytesIO

_logger = logging.getLogger(__name__)


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    whatsapp_endpoint_url = fields.Char(
        string="WhatsApp API Endpoint",
        config_parameter="whatsapp_invoice_sender.endpoint_url",
        help="Endpoint for sending files, e.g. https://host/send/file",
    )
    whatsapp_basic_auth = fields.Char(
        string="WhatsApp Basic Auth Header",
        config_parameter="whatsapp_invoice_sender.basic_auth",
        help="Full Authorization header value, e.g. Basic abc123",
    )
    whatsapp_default_caption = fields.Char(
        string="Default Caption",
        config_parameter="whatsapp_invoice_sender.default_caption",
        default="Invoice",
    )
    whatsapp_is_forwarded = fields.Boolean(
        string="Is Forwarded",
        config_parameter="whatsapp_invoice_sender.is_forwarded",
        default=False,
    )
    whatsapp_report_name = fields.Char(
        string="Invoice Report Name",
        config_parameter="whatsapp_invoice_sender.report_name",
        default="ram_store.estimate_report_template",
        help="Technical report_name for the PDF",
    )
    whatsapp_device_id = fields.Char(
        string="X-Device-Id",
        config_parameter="whatsapp_invoice_sender.device_id",
        help="Device ID for the WhatsApp API header",
    )


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_send_whatsapp_invoice(self):
        for move in self:
            if move.move_type not in ("out_invoice", "out_refund"):
                raise UserError(_("WhatsApp sending is only for customer invoices/credit notes."))
            if move.state != "posted":
                raise UserError(_("Please post the invoice before sending."))

            config = move._get_whatsapp_config()
            phone = move._get_whatsapp_phone()
            caption = move._get_whatsapp_caption(config)


            company = move.company_id
            send_type = move.company_id.odh_send_invoice

            if send_type == 'pdf':
                file_content, filename = move._get_invoice_pdf(config)
                mime_type = 'application/pdf'
            else:
                file_content, filename = move._get_invoice_image(config)
                mime_type = 'image/png'
            headers = {
                "Authorization": config["basic_auth"],
                "X-Device-Id": config["device_id"],
            }

            data = {
                "phone": phone,
                "caption": caption,
                "is_forwarded": "true" if config["is_forwarded"] else "false",
            }
            files = {
                    "file": (filename, file_content, mime_type),
            }

            try:
                response = requests.post(
                    config["endpoint_url"],
                    headers=headers,
                    data=data,
                    files=files,
                    timeout=30,
                )
            except Exception as exc:
                _logger.exception("WhatsApp API request failed")
                raise UserError(_("WhatsApp API request failed: %s") % exc) from exc

            if response.status_code >= 300:
                _logger.error("WhatsApp API error %s: %s", response.status_code, response.text)
                raise UserError(
                    _("WhatsApp API error %s: %s")
                    % (response.status_code, response.text or _("No response body"))
                )

            move.message_post(
                body=_("Invoice sent via WhatsApp to %s.") % phone,
                message_type="comment",
            )

        return {
            'effect': {
                'fadeout': 'slow',
                'message': 'Invoice sent successfully!',
                'type': 'rainbow_man',
            },
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Success'),
                'message': _('Invoice sent via WhatsApp successfully!'),
                'type': 'success',
                'sticky': False,
            }
        }

    def _get_whatsapp_config(self):
        self.ensure_one()
        params = self.env["ir.config_parameter"].sudo()
        endpoint_url = params.get_param("whatsapp_invoice_sender.endpoint_url")
        basic_auth = params.get_param("whatsapp_invoice_sender.basic_auth")
        default_caption = params.get_param("whatsapp_invoice_sender.default_caption") or "Invoice"
        report_name = params.get_param("whatsapp_invoice_sender.report_name") or "ram_store.estimate_report_template"
        is_forwarded = params.get_param("whatsapp_invoice_sender.is_forwarded")
        device_id = params.get_param("whatsapp_invoice_sender.device_id")

        if not endpoint_url:
            raise UserError(_("WhatsApp endpoint URL is not configured."))
        if not basic_auth:
            raise UserError(_("WhatsApp Basic Auth header is not configured."))

        return {
            "endpoint_url": endpoint_url.strip(),
            "basic_auth": basic_auth.strip(),
            "default_caption": default_caption,
            "report_name": report_name.strip(),
            "is_forwarded": is_forwarded in ("1", "true", "True", True),
            "device_id": device_id.strip() if device_id else "",
        }

    def _get_whatsapp_phone(self):
        self.ensure_one()
        _logger.info("Customer: %s", self.partner_id.name)
        _logger.info("Mobile: %s", self.partner_id.mobile)
        _logger.info("Phone: %s", self.partner_id.phone)
        phone = self.partner_id.mobile or self.partner_id.phone
        if not phone:
            raise UserError(_("Customer phone/mobile is missing."))
        return phone.replace(" ", "")

    from pdf2image import convert_from_bytes
    from io import BytesIO

    def _get_invoice_image(self, config):
        self.ensure_one()

        report_name = "ram_store.estimate_report_template"

        report_action = self.env["ir.actions.report"].search(
            [("report_name", "=", report_name)], limit=1
        )

        if not report_action:
            raise UserError(_("Invoice report is not available: %s") % report_name)

        data = {'doc_types': ['original_copy']}

        # Generate PDF
        pdf_content, _ = self.env["ir.actions.report"]._render_qweb_pdf(
            report_action.report_name,
            self.id,
            data=data
        )

        # Convert pdf first page to image
        images = convert_from_bytes(
            pdf_content,
            dpi=300,
            poppler_path=r"C:\poppler\Library\bin"
        )
        if not images:
            raise UserError(_("Unable to generate invoice image."))

        image = images[0]

        image_io = BytesIO()
        image.save(image_io, format='PNG')

        image_content = image_io.getvalue()

        filename = "%s.png" % (self.name or "invoice")

        return image_content, filename

    def _get_invoice_pdf(self, config):
        self.ensure_one()

        report_name = config.get("report_name")

        report_action = self.env["ir.actions.report"].search(
            [("report_name", "=", report_name)],
            limit=1
        )

        if not report_action:
            raise UserError(_("Invoice PDF report is not available"))

        data = {'doc_types': ['original_copy']}

        pdf_content, _ = self.env["ir.actions.report"]._render_qweb_pdf(
            report_action.report_name,
            self.id,
            data=data
        )

        filename = "%s.pdf" % (self.name or "invoice")

        return pdf_content, filename

    def _get_whatsapp_caption(self, config):
        self.ensure_one()
        default_caption = config.get("default_caption") or "Invoice"
        return "%s %s" % (default_caption, self.name or "")
