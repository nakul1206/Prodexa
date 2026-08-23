export const initialProducts = [
  {
    "product_id": "HV-200",
    "product_name": "Hydraulic Valve HV-200",
    "category": "Industrial Valve",
    "manufacturer": "HydroTech Industries",
    "completeness_score": 94,
    "overall_confidence": 96,
    "review_required": true,
    "file_name": "HV-200_Datasheet.pdf",
    "file_size": "2.4 MB",
    "analyzed_at": "Just now",
    "attributes": [
      {
        "id": "attr-001",
        "name": "Maximum Pressure",
        "value": "200",
        "unit": "bar",
        "normalized_value": "200",
        "normalized_unit": "bar",
        "confidence": 98,
        "status": "verified",
        "source": {
          "file": "HV-200_Datasheet.pdf",
          "page": 4
        },
        "evidence": "Maximum operating pressure: 200 bar"
      },
      {
        "id": "attr-002",
        "name": "Body Material",
        "value": "Stainless Steel 316",
        "unit": null,
        "normalized_value": "SS316",
        "normalized_unit": null,
        "confidence": 96,
        "status": "verified",
        "source": {
          "file": "HV-200_Datasheet.pdf",
          "page": 2
        },
        "evidence": "Valve body constructed from Stainless Steel 316."
      },
      {
        "id": "attr-003",
        "name": "Operating Temperature",
        "value": "-20 to 120",
        "unit": "°C",
        "normalized_value": "-20 to 120",
        "normalized_unit": "°C",
        "confidence": 91,
        "status": "verified",
        "source": {
          "file": "HV-200_Datasheet.pdf",
          "page": 5
        },
        "evidence": "Operating temperature range: -20°C to +120°C."
      },
      {
        "id": "attr-004",
        "name": "Weight",
        "value": "4.8",
        "unit": "kg",
        "normalized_value": "4.8",
        "normalized_unit": "kg",
        "confidence": 63,
        "status": "inferred",
        "source": {
          "file": "HV-200_Datasheet.pdf",
          "page": 6
        },
        "evidence": "Approximate valve assembly weight is listed in the dimensional specifications."
      },
      {
        "id": "attr-005",
        "name": "Ingress Protection",
        "value": null,
        "unit": null,
        "normalized_value": null,
        "normalized_unit": null,
        "confidence": 0,
        "status": "missing",
        "source": {
          "file": null,
          "page": null
        },
        "evidence": null
      }
    ],
    "conflicts": [
      {
        "id": "conflict-001",
        "attribute_name": "Maximum Pressure",
        "values": [
          {
            "source": "Product Website",
            "value": "200 bar",
            "page": null
          },
          {
            "source": "Technical Catalog",
            "value": "250 bar",
            "page": 7
          }
        ],
        "status": "review"
      }
    ]
  },
  {
    "product_id": "CP-450",
    "product_name": "Centrifugal Pump CP-450",
    "category": "Pumps & Fluid Systems",
    "manufacturer": "Apex Flow Dynamics",
    "completeness_score": 100,
    "overall_confidence": 97,
    "review_required": false,
    "file_name": "CP450_TechSpec_Rev3.pdf",
    "file_size": "3.1 MB",
    "analyzed_at": "2 hours ago",
    "attributes": [
      {
        "id": "attr-101",
        "name": "Nominal Flow Rate",
        "value": "450",
        "unit": "m³/h",
        "normalized_value": "450",
        "normalized_unit": "m³/h",
        "confidence": 99,
        "status": "verified",
        "source": {
          "file": "CP450_TechSpec_Rev3.pdf",
          "page": 3
        },
        "evidence": "Nominal delivery capacity: 450 m³/h at rated speed 1450 RPM."
      },
      {
        "id": "attr-102",
        "name": "Total Dynamic Head",
        "value": "85",
        "unit": "m",
        "normalized_value": "85",
        "normalized_unit": "m",
        "confidence": 97,
        "status": "verified",
        "source": {
          "file": "CP450_TechSpec_Rev3.pdf",
          "page": 3
        },
        "evidence": "Total dynamic head capability: 85 meters at peak efficiency point."
      },
      {
        "id": "attr-103",
        "name": "Motor Rating",
        "value": "55",
        "unit": "kW",
        "normalized_value": "55",
        "normalized_unit": "kW",
        "confidence": 98,
        "status": "verified",
        "source": {
          "file": "CP450_TechSpec_Rev3.pdf",
          "page": 4
        },
        "evidence": "Drive motor rating: 55 kW IE3 heavy duty electric motor."
      },
      {
        "id": "attr-104",
        "name": "Impeller Material",
        "value": "Duplex Stainless Steel",
        "unit": null,
        "normalized_value": "Duplex SS (1.4462)",
        "normalized_unit": null,
        "confidence": 95,
        "status": "verified",
        "source": {
          "file": "CP450_TechSpec_Rev3.pdf",
          "page": 2
        },
        "evidence": "Closed impeller precision-cast in Duplex Stainless Steel 1.4462."
      },
      {
        "id": "attr-105",
        "name": "Flange Connection",
        "value": "DN 150 PN16",
        "unit": null,
        "normalized_value": "DIN EN 1092-2 DN150",
        "normalized_unit": null,
        "confidence": 96,
        "status": "verified",
        "source": {
          "file": "CP450_TechSpec_Rev3.pdf",
          "page": 5
        },
        "evidence": "Suction and discharge flanges drilled to DIN EN 1092-2 PN16 specifications."
      }
    ],
    "conflicts": []
  },
  {
    "product_id": "EM-300",
    "product_name": "Electric Motor EM-300",
    "category": "Industrial Motor",
    "manufacturer": "MagnaDrive Systems",
    "completeness_score": 88,
    "overall_confidence": 89,
    "review_required": true,
    "file_name": "EM-300_Series_Manual.pdf",
    "file_size": "1.8 MB",
    "analyzed_at": "Yesterday",
    "attributes": [
      {
        "id": "attr-201",
        "name": "Rated Output Power",
        "value": "30",
        "unit": "kW",
        "normalized_value": "30",
        "normalized_unit": "kW",
        "confidence": 99,
        "status": "verified",
        "source": {
          "file": "EM-300_Series_Manual.pdf",
          "page": 1
        },
        "evidence": "Continuous rated power output: 30 kW (40 HP) @ S1 continuous duty."
      },
      {
        "id": "attr-202",
        "name": "Rated Voltage",
        "value": "400 / 690",
        "unit": "V",
        "normalized_value": "400/690",
        "normalized_unit": "V",
        "confidence": 95,
        "status": "verified",
        "source": {
          "file": "EM-300_Series_Manual.pdf",
          "page": 2
        },
        "evidence": "Dual voltage rating: 400V Delta / 690V Star, 50 Hz."
      },
      {
        "id": "attr-203",
        "name": "Synchronous Speed",
        "value": "3000",
        "unit": "RPM",
        "normalized_value": "3000",
        "normalized_unit": "RPM",
        "confidence": 92,
        "status": "verified",
        "source": {
          "file": "EM-300_Series_Manual.pdf",
          "page": 2
        },
        "evidence": "Synchronous speed: 3000 RPM (2 pole configuration)."
      },
      {
        "id": "attr-204",
        "name": "Energy Efficiency Class",
        "value": "IE4 Super Premium",
        "unit": null,
        "normalized_value": "IE4",
        "normalized_unit": null,
        "confidence": 88,
        "status": "inferred",
        "source": {
          "file": "EM-300_Series_Manual.pdf",
          "page": 3
        },
        "evidence": "Tested 94.8% full load efficiency conforms to IEC 60034-30-1 IE4 classification."
      },
      {
        "id": "attr-205",
        "name": "Ingress Protection",
        "value": "IP55",
        "unit": null,
        "normalized_value": "IP55",
        "normalized_unit": null,
        "confidence": 74,
        "status": "inferred",
        "source": {
          "file": "EM-300_Series_Manual.pdf",
          "page": 4
        },
        "evidence": "Standard sealed terminal box and shaft seals indicate standard IP55 protection."
      }
    ],
    "conflicts": [
      {
        "id": "conflict-002",
        "attribute_name": "Mounting Type",
        "values": [
          {
            "source": "Datasheet Summary",
            "value": "Foot Mount (IM B3)",
            "page": 1
          },
          {
            "source": "Dimensional Drawing",
            "value": "Flange Mount (IM B5)",
            "page": 8
          }
        ],
        "status": "review"
      }
    ]
  }
];

export const sampleUploadOptions = [
  {
    "fileName": "HV-200_Datasheet.pdf",
    "fileSize": "2.4 MB",
    "productId": "HV-200",
    "title": "Hydraulic Valve HV-200",
    "category": "Industrial Valve"
  },
  {
    "fileName": "CP450_TechSpec_Rev3.pdf",
    "fileSize": "3.1 MB",
    "productId": "CP-450",
    "title": "Centrifugal Pump CP-450",
    "category": "Pumps & Fluid Systems"
  },
  {
    "fileName": "EM-300_Series_Manual.pdf",
    "fileSize": "1.8 MB",
    "productId": "EM-300",
    "title": "Electric Motor EM-300",
    "category": "Industrial Motor"
  }
];
