# Samples

## Good outputs

### Good 1: test-00000 (table)

Gold:

```json
{
  "vendor": "Summit Ridge Supply",
  "parents": [
    {
      "parent_name": "Poly Mailer",
      "category": "Packaging",
      "skus": [
        {
          "sku": "132080",
          "attributes": {
            "size": "10x8x4 in",
            "material": "White",
            "pack": "25/bd"
          }
        },
        {
          "sku": "272002",
          "attributes": {
            "size": "12x12x8 in",
            "material": "White",
            "pack": "25/bd"
          }
        }
      ]
    },
    {
      "parent_name": "Poly Blend Drape",
      "category": "Fabrics",
      "skus": [
        {
          "sku": "210713",
          "attributes": {
            "width": "48 in",
            "color": "Cream",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "332697",
          "attributes": {
            "width": "108 in",
            "color": "Ruby",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "834039",
          "attributes": {
            "width": "60 in",
            "color": "Ruby",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "143668",
          "attributes": {
            "width": "54 in",
            "color": "Teal",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "529191",
          "attributes": {
            "width": "54 in",
            "color": "Natural",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "735834",
          "attributes": {
            "width": "48 in",
            "color": "Teal",
            "pack": "10 yd roll"
          }
        }
      ]
    },
    {
      "parent_name": "Teaspoon",
      "category": "Cutlery",
      "skus": [
        {
          "sku": "CT3592",
          "attributes": {
            "finish": "Satin",
            "weight": "Light",
            "pack": "12/dz"
          }
        },
        {
          "sku": "CT3597",
          "attributes": {
            "finish": "Black PVD",
            "weight": "Light",
            "pack": "12/dz"
          }
        }
      ]
    }
  ],
  "unmatched": [
    {
      "sku": "ES13054",
      "name": "Chalkboard Easel Sign",
      "category": "Front of House"
    },
    {
      "sku": "ES50307",
      "name": "Chalkboard Easel Sign",
      "category": "Front of House"
    }
  ]
}
```

Prediction:

```json
{
  "vendor": "Summit Ridge Supply",
  "parents": [
    {
      "parent_name": "Poly Mailer",
      "category": "Packaging",
      "skus": [
        {
          "sku": "132080",
          "attributes": {
            "size": "10x8x4 in",
            "material": "White",
            "pack": "25/bd"
          }
        },
        {
          "sku": "272002",
          "attributes": {
            "size": "12x12x8 in",
            "material": "White",
            "pack": "25/bd"
          }
        }
      ]
    },
    {
      "parent_name": "Poly Blend Drape",
      "category": "Fabrics",
      "skus": [
        {
          "sku": "210713",
          "attributes": {
            "width": "48 in",
            "color": "Cream",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "332697",
          "attributes": {
            "width": "108 in",
            "color": "Ruby",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "834039",
          "attributes": {
            "width": "60 in",
            "color": "Ruby",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "143668",
          "attributes": {
            "width": "54 in",
            "color": "Teal",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "529191",
          "attributes": {
            "width": "54 in",
            "color": "Natural",
            "pack": "10 yd roll"
          }
        },
        {
          "sku": "735834",
          "attributes": {
            "width": "48 in",
            "color": "Teal",
            "pack": "10 yd roll"
          }
        }
      ]
    },
    {
      "parent_name": "Teaspoon",
      "category": "Cutlery",
      "skus": [
        {
          "sku": "CT3592",
          "attributes": {
            "finish": "Satin",
            "weight": "Light",
            "pack": "12/dz"
          }
        },
        {
          "sku": "CT3597",
          "attributes": {
            "finish": "Black PVD",
            "weight": "Light",
            "pack": "12/dz"
          }
        }
      ]
    }
  ],
  "unmatched": [
    {
      "sku": "ES13054",
      "name": "Chalkboard Easel Sign",
      "category": "Front of House"
    },
    {
      "sku": "ES50307",
      "name": "Chalkboard Easel Sign",
      "category": "Front of House"
    }
  ]
}
```

### Good 2: test-00001 (markdown)

Gold:

```json
{
  "vendor": "Brightmoor Distributors",
  "parents": [
    {
      "parent_name": "Primer Sealer",
      "category": "Paint",
      "skus": [
        {
          "sku": "846888",
          "attributes": {
            "size": "5 gal",
            "color": "Forest Green",
            "pack": "each"
          }
        },
        {
          "sku": "155667",
          "attributes": {
            "size": "1 qt",
            "color": "Forest Green",
            "pack": "each"
          }
        }
      ]
    },
    {
      "parent_name": "Caster Wheel",
      "category": "Furniture Hardware",
      "skus": [
        {
          "sku": "FH7015",
          "attributes": {
            "size": "4 in",
            "finish": "Brushed Nickel",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7017",
          "attributes": {
            "size": "4 in",
            "finish": "Brass",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7026",
          "attributes": {
            "size": "4 in",
            "finish": "Matte Black",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7020",
          "attributes": {
            "size": "8 in",
            "finish": "Brushed Nickel",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7021",
          "attributes": {
            "size": "8 in",
            "finish": "Brass",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7025",
          "attributes": {
            "size": "8 in",
            "finish": "Matte Black",
            "pack": "10/pk"
          }
        }
      ]
    }
  ],
  "unmatched": []
}
```

Prediction:

```json
{
  "vendor": "Brightmoor Distributors",
  "parents": [
    {
      "parent_name": "Primer Sealer",
      "category": "Paint",
      "skus": [
        {
          "sku": "846888",
          "attributes": {
            "size": "5 gal",
            "color": "Forest Green",
            "pack": "each"
          }
        },
        {
          "sku": "155667",
          "attributes": {
            "size": "1 qt",
            "color": "Forest Green",
            "pack": "each"
          }
        }
      ]
    },
    {
      "parent_name": "Caster Wheel",
      "category": "Furniture Hardware",
      "skus": [
        {
          "sku": "FH7015",
          "attributes": {
            "size": "4 in",
            "finish": "Brushed Nickel",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7017",
          "attributes": {
            "size": "4 in",
            "finish": "Brass",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7026",
          "attributes": {
            "size": "4 in",
            "finish": "Matte Black",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7020",
          "attributes": {
            "size": "8 in",
            "finish": "Brushed Nickel",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7021",
          "attributes": {
            "size": "8 in",
            "finish": "Brass",
            "pack": "10/pk"
          }
        },
        {
          "sku": "FH7025",
          "attributes": {
            "size": "8 in",
            "finish": "Matte Black",
            "pack": "10/pk"
          }
        }
      ]
    }
  ],
  "unmatched": []
}
```

### Good 3: test-00003 (inline)

Gold:

```json
{
  "vendor": "Kestrel Industrial",
  "parents": [
    {
      "parent_name": "Diner Mug",
      "category": "Drinkware",
      "skus": [
        {
          "sku": "MG7690",
          "attributes": {
            "size": "16 oz",
            "color": "Sage",
            "pack": "6/cs"
          }
        },
        {
          "sku": "MG7688",
          "attributes": {
            "size": "12 oz",
            "color": "Sage",
            "pack": "6/cs"
          }
        }
      ]
    },
    {
      "parent_name": "Hard Hat",
      "category": "Safety Gear",
      "skus": [
        {
          "sku": "657171",
          "attributes": {
            "size": "L",
            "color": "Yellow",
            "pack": "100/bx"
          }
        },
        {
          "sku": "458632",
          "attributes": {
            "size": "XL",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "883269",
          "attributes": {
            "size": "S",
            "color": "Lime",
            "pack": "100/bx"
          }
        },
        {
          "sku": "830344",
          "attributes": {
            "size": "S",
            "color": "Yellow",
            "pack": "100/bx"
          }
        },
        {
          "sku": "580514",
          "attributes": {
            "size": "M",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "896698",
          "attributes": {
            "size": "M",
            "color": "Yellow",
            "pack": "100/bx"
          }
        }
      ]
    }
  ],
  "unmatched": []
}
```

Prediction:

```json
{
  "vendor": "Kestrel Industrial",
  "parents": [
    {
      "parent_name": "Diner Mug",
      "category": "Drinkware",
      "skus": [
        {
          "sku": "MG7690",
          "attributes": {
            "size": "16 oz",
            "color": "Sage",
            "pack": "6/cs"
          }
        },
        {
          "sku": "MG7688",
          "attributes": {
            "size": "12 oz",
            "color": "Sage",
            "pack": "6/cs"
          }
        }
      ]
    },
    {
      "parent_name": "Hard Hat",
      "category": "Safety Gear",
      "skus": [
        {
          "sku": "657171",
          "attributes": {
            "size": "L",
            "color": "Yellow",
            "pack": "100/bx"
          }
        },
        {
          "sku": "458632",
          "attributes": {
            "size": "XL",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "883269",
          "attributes": {
            "size": "S",
            "color": "Lime",
            "pack": "100/bx"
          }
        },
        {
          "sku": "830344",
          "attributes": {
            "size": "S",
            "color": "Yellow",
            "pack": "100/bx"
          }
        },
        {
          "sku": "580514",
          "attributes": {
            "size": "M",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "896698",
          "attributes": {
            "size": "M",
            "color": "Yellow",
            "pack": "100/bx"
          }
        }
      ]
    }
  ],
  "unmatched": []
}
```

## Worst failures

### Failure 1: test-00178 (matrix)

Cause: SKU set did not match gold; variants or standalone items were dropped or invented.

Gold:

```json
{
  "vendor": "Summit Ridge Supply",
  "parents": [
    {
      "parent_name": "Dinner Fork",
      "category": "Cutlery",
      "skus": [
        {
          "sku": "659032",
          "attributes": {
            "finish": "Black PVD",
            "weight": "Light",
            "pack": "24/dz"
          }
        },
        {
          "sku": "608481",
          "attributes": {
            "finish": "Mirror",
            "weight": "Light",
            "pack": "24/dz"
          }
        }
      ]
    },
    {
      "parent_name": "Enamel Spray Paint",
      "category": "Paint",
      "skus": [
        {
          "sku": "PN-1GAL-BARN",
          "attributes": {
            "size": "1 gal",
            "color": "Barn Red",
            "pack": "2/cs"
          }
        },
        {
          "sku": "PN-1GAL-EGGS",
          "attributes": {
            "size": "1 gal",
            "color": "Eggshell White",
            "pack": "2/cs"
          }
        },
        {
          "sku": "PN-1GAL-STOR",
          "attributes": {
            "size": "1 gal",
            "color": "Storm Gray",
            "pack": "2/cs"
          }
        },
        {
          "sku": "PN-1QT-BARN",
          "attributes": {
            "size": "1 qt",
            "color": "Barn Red",
            "pack": "2/cs"
          }
        },
        {
          "sku": "PN-1QT-EGGS",
          "attributes": {
            "size": "1 qt",
            "color": "Eggshell White",
            "pack": "2/cs"
          }
        },
        {
          "sku": "PN-1QT-STOR",
          "attributes": {
            "size": "1 qt",
            "color": "Storm Gray",
            "pack": "2/cs"
          }
        }
      ]
    }
  ],
  "unmatched": [
    {
      "sku": "SP66753",
      "name": "Heavy Duty Staple Gun",
      "category": "Hand Tools"
    },
    {
      "sku": "BT68549",
      "name": "Bar Towel Rack",
      "category": "Kitchen Accessories"
    },
    {
      "sku": "LP20443",
      "name": "Cordless Label Printer",
      "category": "Office"
    }
  ]
}
```

Prediction:

```
{"vendor":"Summit Ridge Supply","parents":[{"parent_name":"Dinner Fork","category":"Cutlery","skus":[{"sku":"659032","attributes":{"finish":"Black PVD","weight":"Light","pack":"24/dz"}},{"sku":"608481","attributes":{"finish":"Mirror","weight":"Light","pack":"24/dz"}}]}],"unmatched":[{"sku":"SP66753","name":"Heavy Duty Staple Gun","category":"Hand Tools"},{"sku":"BT68549","name":"Bar Towel Rack","category":"Kitchen Accessories"},{"sku":"LP20443","name":"Cordless Label Printer","category":"Office"}]}
```

### Failure 2: test-00195 (matrix)

Cause: SKU set did not match gold; variants or standalone items were dropped or invented.

Gold:

```json
{
  "vendor": "Kestrel Industrial",
  "parents": [
    {
      "parent_name": "Ceramic Pot",
      "category": "Garden",
      "skus": [
        {
          "sku": "GD-6IN-TERR",
          "attributes": {
            "size": "6 in",
            "color": "Terracotta",
            "pack": "6/cs"
          }
        },
        {
          "sku": "GD-6IN-CHAR",
          "attributes": {
            "size": "6 in",
            "color": "Charcoal",
            "pack": "6/cs"
          }
        },
        {
          "sku": "GD-8IN-TERR",
          "attributes": {
            "size": "8 in",
            "color": "Terracotta",
            "pack": "6/cs"
          }
        },
        {
          "sku": "GD-8IN-CHAR",
          "attributes": {
            "size": "8 in",
            "color": "Charcoal",
            "pack": "6/cs"
          }
        },
        {
          "sku": "GD-12IN-TERR",
          "attributes": {
            "size": "12 in",
            "color": "Terracotta",
            "pack": "6/cs"
          }
        },
        {
          "sku": "GD-4IN-CREA",
          "attributes": {
            "size": "4 in",
            "color": "Cream",
            "pack": "6/cs"
          }
        },
        {
          "sku": "GD-4IN-CHAR",
          "attributes": {
            "size": "4 in",
            "color": "Charcoal",
            "pack": "6/cs"
          }
        }
      ]
    },
    {
      "parent_name": "Hi-Vis Vest",
      "category": "Safety Gear",
      "skus": [
        {
          "sku": "128952",
          "attributes": {
            "size": "L",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "937396",
          "attributes": {
            "size": "L",
            "color": "Lime",
            "pack": "100/bx"
          }
        },
        {
          "sku": "546708",
          "attributes": {
            "size": "L",
            "color": "Yellow",
            "pack": "100/bx"
          }
        },
        {
          "sku": "341025",
          "attributes": {
            "size": "M",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "400475",
          "attributes": {
            "size": "M",
            "color": "Lime",
            "pack": "100/bx"
          }
        },
        {
          "sku": "740285",
          "attributes": {
            "size": "M",
            "color": "Yellow",
            "pack": "100/bx"
          }
        },
        {
          "sku": "958635",
          "attributes": {
            "size": "S",
            "color": "Orange",
            "pack": "100/bx"
          }
        },
        {
          "sku": "706273",
          "attributes": {
            "size": "S",
            "color": "Lime",
            "pack": "100/bx"
          }
        },
        {
          "sku": "782228",
          "attributes": {
            "size": "S",
            "color": "Yellow",
            "pack": "100/bx"
          }
        }
      ]
    },
    {
      "parent_name": "Enamel Spray Paint",
      "category": "Paint",
      "skus": [
        {
          "sku": "651458",
          "attributes": {
            "size": "1 qt",
            "color": "Storm Gray",
            "pack": "each"
          }
        },
        {
          "sku": "967462",
          "attributes": {
            "size": "1 gal",
            "color": "Storm Gray",
            "pack": "each"
          }
        }
      ]
    }
  ],
  "unmatched": [
    {
      "sku": "WS30714",
      "name": "Wire Shelving Unit",
      "category": "Storage"
    },
    {
      "sku": "MT84896",
      "name": "Magnetic Parts Tray",
      "category": "Hand Tools"
    },
    {
      "sku": "EW75102",
      "name": "Emergency Eyewash Station",
      "category": "Safety Gear"
    }
  ]
}
```

Prediction:

```
{"vendor":"Kestrel Industrial","parents":[{"parent_name":"Ceramic Pot","category":"Garden","skus":[{"sku":"GD-6IN-TERR","attributes":{"size":"6 in","color":"Terracotta","pack":"6/cs"}},{"sku":"GD-6IN-CHAR","attributes":{"size":"6 in","color":"Charcoal","pack":"6/cs"}},{"sku":"GD-8IN-TERR","attributes":{"size":"8 in","color":"Terracotta","pack":"6/cs"}},{"sku":"GD-8IN-CHAR","attributes":{"size":"8 in","color":"Charcoal","pack":"6/cs"}},{"sku":"GD-12IN-TERR","attributes":{"size":"12 in","color":"Terracotta","pack":"6/cs"}},{"sku":"GD-4IN-CREA","attributes":{"size":"4 in","color":"Cream","pack":"6/cs"}},{"sku":"GD-4IN-CHAR","attributes":{"size":"4 in","color":"Charcoal","pack":"6/cs"}}]},{"parent_name":"Enamel Spray Paint","category":"Paint","skus":[{"sku":"651458","attributes":{"size":"1 qt","color":"Storm Gray","pack":"each"}},{"sku":"967462","attributes":{"size":"1 gal","color":"Storm Gray","pack":"each"}}]}],"unmatched":[{"sku":"WS30714","name":"Wire Shelving Unit","category":"Storage"},{"sku":"MT84896","name":"Magnetic Parts Tray","category":"Hand Tools"},{"sku":"EW75102","name":"Emergency Eyewash Station","category":"Safety Gear"}]}
```

### Failure 3: test-00097 (matrix)

Cause: SKU set did not match gold; variants or standalone items were dropped or invented.

Gold:

```json
{
  "vendor": "Brightmoor Distributors",
  "parents": [
    {
      "parent_name": "Drawer Slide",
      "category": "Furniture Hardware",
      "skus": [
        {
          "sku": "FH-8IN-BRUS",
          "attributes": {
            "size": "8 in",
            "finish": "Brushed Nickel",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-8IN-MATT",
          "attributes": {
            "size": "8 in",
            "finish": "Matte Black",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-8IN-BRAS",
          "attributes": {
            "size": "8 in",
            "finish": "Brass",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-3IN-BRUS",
          "attributes": {
            "size": "3 in",
            "finish": "Brushed Nickel",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-3IN-MATT",
          "attributes": {
            "size": "3 in",
            "finish": "Matte Black",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-3IN-BRAS",
          "attributes": {
            "size": "3 in",
            "finish": "Brass",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-6IN-BRUS",
          "attributes": {
            "size": "6 in",
            "finish": "Brushed Nickel",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-6IN-MATT",
          "attributes": {
            "size": "6 in",
            "finish": "Matte Black",
            "pack": "25/pk"
          }
        },
        {
          "sku": "FH-6IN-BRAS",
          "attributes": {
            "size": "6 in",
            "finish": "Brass",
            "pack": "25/pk"
          }
        }
      ]
    },
    {
      "parent_name": "Drawer Slide",
      "category": "Furniture Hardware",
      "skus": [
        {
          "sku": "814403",
          "attributes": {
            "size": "8 in",
            "finish": "Matte Black",
            "pack": "25/pk"
          }
        },
        {
          "sku": "883785",
          "attributes": {
            "size": "3 in",
            "finish": "Brushed Nickel",
            "pack": "25/pk"
          }
        },
        {
          "sku": "805129",
          "attributes": {
            "size": "8 in",
            "finish": "Brushed Nickel",
            "pack": "25/pk"
          }
        },
        {
          "sku": "722795",
          "attributes": {
            "size": "3 in",
            "finish": "Matte Black",
            "pack": "25/pk"
          }
        },
        {
          "sku": "870515",
          "attributes": {
            "size": "6 in",
            "finish": "Matte Black",
            "pack": "25/pk"
          }
        }
      ]
    },
    {
      "parent_name": "Enamel Spray Paint",
      "category": "Paint",
      "skus": [
        {
          "sku": "939083",
          "attributes": {
            "size": "1 qt",
            "color": "Eggshell White",
            "pack": "2/cs"
          }
        },
        {
          "sku": "131187",
          "attributes": {
            "size": "5 gal",
            "color": "Eggshell White",
            "pack": "2/cs"
          }
        },
        {
          "sku": "760100",
          "attributes": {
            "size": "1 gal",
            "color": "Barn Red",
            "pack": "2/cs"
          }
        },
        {
          "sku": "281175",
          "attributes": {
            "size": "5 gal",
            "color": "Forest Green",
            "pack": "2/cs"
          }
        },
        {
          "sku": "110360",
          "attributes": {
            "size": "1 qt",
            "color": "Storm Gray",
            "pack": "2/cs"
          }
        },
        {
          "sku": "485351",
          "attributes": {
            "size": "1 gal",
            "color": "Storm Gray",
            "pack": "2/cs"
          }
        },
        {
          "sku": "489451",
          "attributes": {
            "size": "5 gal",
            "color": "Barn Red",
            "pack": "2/cs"
          }
        }
      ]
    }
  ],
  "unmatched": [
    {
      "sku": "BT83161",
      "name": "Bar Towel Rack",
      "category": "Kitchen Accessories"
    }
  ]
}
```

Prediction:

```
{"vendor":"Brightmoor Distributors","parents":[{"parent_name":"Drawer Slide","category":"Furniture Hardware","skus":[{"sku":"814403","attributes":{"size":"8 in","finish":"Matte Black","pack":"25/pk"}},{"sku":"883785","attributes":{"size":"3 in","finish":"Brushed Nickel","pack":"25/pk"}},{"sku":"805129","attributes":{"size":"8 in","finish":"Brushed Nickel","pack":"25/pk"}},{"sku":"722795","attributes":{"size":"3 in","finish":"Matte Black","pack":"25/pk"}},{"sku":"870515","attributes":{"size":"6 in","finish":"Matte Black","pack":"25/pk"}}]},{"parent_name":"Enamel Spray Paint","category":"Paint","skus":[{"sku":"939083","attributes":{"size":"1 qt","color":"Eggshell White","pack":"2/cs"}},{"sku":"131187","attributes":{"size":"5 gal","color":"Eggshell White","pack":"2/cs"}},{"sku":"760100","attributes":{"size":"1 gal","color":"Barn Red","pack":"2/cs"}},{"sku":"281175","attributes":{"size":"5 gal","color":"Forest Green","pack":"2/cs"}},{"sku":"110360","attributes":{"size":"1 qt","color":"Storm Gray","pack":"2/cs"}},{"sku":"485351","attributes":{"size":"1 gal","color":"Storm Gray","pack":"2/cs"}},{"sku":"489451","attributes":{"size":"5 gal","color":"Barn Red","pack":"2/cs"}}]}],"unmatched":[{"sku":"BT83161","name":"Bar Towel Rack","category":"Kitchen Accessories"}]}
```

