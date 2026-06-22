from odoo import api,fields, models


class EstateProperty(models.Model):
    _inherit = ["estate.property"]

    def action_sold(self):
        print("Invoice creation satrted hello world")
        amount = self.selling_price*0.06
        values ={'move_type': 'out_invoice',
                 'partner_id':self.buyer.id,
                 'journal_id':1,
                 'invoice_line_ids':[
                     (0,0,{'quantity': 1.0,
                     'name': 'Administrative fees',
                     'price_unit': 100.00,}),
                     (0,0,{'quantity': 1.0,
                     'name': '6% of the selling price',
                     'price_unit': amount,}),
                     
                 ]}
        invoice = self.env['account.move'].create(values)
        return super().action_sold()