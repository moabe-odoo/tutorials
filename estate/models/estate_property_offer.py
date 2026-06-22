from odoo import api,fields, models
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError, ValidationError

class EstatePropertyOffer(models.Model):

    _name='estate.property.offer'
    _description="customer offer"
    _order = "price desc"    

    price= fields.Float()
    status = fields.Selection([("accepted","Accepted"),("refused","Refused")], copy=False,)
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    property_type_id = fields.Many2one(related="property_id.property_type_id", store=True)

    validity = fields.Integer(string="validity (days)", default=7)
    date_deadline = fields.Date(compute="_compute_deadline",inverse="_inverse_deadline")


    _positive_price = models.Constraint(
        'CHECK (price > 0)',
        "The offer price must be strictly positive"
    )


    @api.model
    def create(self,vals):
        print("property d ----------------------")

        for val in vals:
            property_records = self.env['estate.property'].browse(val['property_id'])

            if property_records.offer_ids:
                max_price = property_records.best_price
                new_offer=val.get('price',0)
                if max_price > new_offer:
                    raise UserError("The offer can't be lower than the existing price")
        
        # property_records=self.env['estate.property'].browse(int(vals['property_id']))
        # print(property_records)

        
        return super().create(vals)




    @api.depends("validity")
    def _compute_deadline(self):

        for record in self:
            record.date_deadline = date.today() + relativedelta(days=record.validity)

    def _inverse_deadline(self):

        for record in self:
            record.validity = (record.date_deadline - date.today()).days

    def action_accept(self):
        self.status = "accepted"
        self.property_id.selling_price = self.price
        self.property_id.buyer = self.partner_id
        self.property_id.state = "offerAccepted"
        return True
    
    def action_refuse(self):
        self.status = "refused"
        return True
