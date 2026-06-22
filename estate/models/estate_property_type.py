from odoo import api,fields, models

class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = "property type"
    _order = "name"

    name = fields.Char(string="Name", required=True)
    sequence = fields.Integer()
    offer_count = fields.Integer(compute="_compute_offer_count")

    property_ids= fields.One2many("estate.property","property_type_id")
    offer_ids= fields.One2many("estate.property.offer","property_type_id")
    
    _unique_name = models.Constraint(
        'unique (name)',
        "The type can be created only once",
    )

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count= len(record.offer_ids)