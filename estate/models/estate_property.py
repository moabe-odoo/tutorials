from odoo import api,fields, models
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError, ValidationError

class EstateProperty(models.Model):
    _name='estate.property'
    _description = "property finder"
    _order = "id desc"

    def availabilityDateCalculation():
        todayDate = date.today()
        offset = relativedelta(months=3)
        return todayDate+offset

    name = fields.Char()
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(copy=False,default=availabilityDateCalculation(),)
    expected_price = fields.Float()
    state = fields.Selection([("new","New"),
                            ("offerReceived","Offer Received"),
                            ("offerAccepted","Offer Accepted"),
                            ("sold","Sold"),("cancelled","Cancelled")],
                            default="new",copy=False,required=True,
                            )
    selling_price = fields.Float(copy=False,readonly=True)
    bedrooms = fields.Integer(default=2,)
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([("north","North"),("south","South"),("east","East"),("west","West")])
    active = fields.Boolean(default=True)
    property_type_id = fields.Many2one(
        "estate.property.type", 
        string="Property Type"
    )
    salesperson = fields.Many2one('res.users', string='Salesperson', index=True, tracking=True, default=lambda self: self.env.user)
    buyer = fields.Many2one("res.partner", string="Buyer", copy=False)
    tag_ids = fields.Many2many("estate.property.tag",string="Tags")
    offer_ids = fields.One2many("estate.property.offer","property_id",string="offers")
    total_area = fields.Integer(compute='_compute_total_area')
    best_price = fields.Float(compute='_compute_best_price')


    _positive_expected_price = models.Constraint(
        'CHECK (expected_price >0)',
        "The expected price must be strictly positive"
    )

    _positive_selling_price = models.Constraint(
        'CHECK (selling_price >=0)',
        "The expected price must be strictly positive"
    )


    @api.ondelete(at_uninstall=False)
    def _unlink_only_new_cancelled(self):
        if self.state != "new" and self.state != "cancelled":
            raise UserError("Only new and cancelled records can e deleted")

    @api.constrains("selling_price")
    def _check_selling_price(self):
        for record in self:
            if any(offer.status =='accepted' for offer in record.offer_ids):
                if record.expected_price*0.9 > record.selling_price :
                    raise ValidationError("The selling price can not be less than 90% of the expected price ")

    @api.depends("living_area","garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            
            record.best_price = 0 if len(record.offer_ids) == 0 else max(item.price for item in record.offer_ids )

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_orientation = "north"
            self.garden_area = 10
        else:
            self.garden_orientation = ''
            self.garden_area = 0

    @api.onchange("offer_ids")
    def _onchange_offer_recieved(self):
        if len(self.offer_ids)>0 and self.state=='new':
            self.state = 'offerReceived'
            

    def action_sold(self):
        if self.state == 'cancelled':
            raise UserError("Cancelled property can't be sold")

        self.state = 'sold'
        return True
    
    def action_cancel(self):
        if self.state == 'sold':
            raise UserError("Sold property can't be cancelled")
        
        self.state = 'cancelled'
        return True

class ResUsers(models.Model):
    _inherit = ["res.users"]
    property_ids = fields.One2many("estate.property","salesperson")