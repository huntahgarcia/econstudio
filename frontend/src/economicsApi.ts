export interface EconomicsInput {
  selling_price: number
  manufacturing: number
  packaging: number
  shipping: number
  fees: number
  units_sold: number
}

export interface EconomicsOutput {
  selling_price: number
  units_sold: number
  manufacturing: number
  packaging: number
  shipping: number
  fees: number
  total_variable_cost_per_unit: number
  revenue: number
  contribution_profit_per_unit: number
  contribution_margin_percentage: number | null
  total_contribution_profit: number
}

const API_URL = 'http://127.0.0.1:8000'

export async function calculateEconomics(
  inputs: EconomicsInput
): Promise<EconomicsOutput> {
  const response = await fetch(
    `${API_URL}/api/economics/calculate`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(inputs),
    }
  )

  if (!response.ok) {
    throw new Error(
      `Economics calculation failed: ${response.status}`
    )
  }

  return response.json()
}


export interface Product {
  id: number
  sku: string
  title: string
}

export interface WeeklySalesRecord {
  week: string
  net_items_sold: number | null
}

export interface WeeklyInventoryRecord {
  week: string
  ending_inventory_units: number | null
  inventory_units_sold: number | null
  days_out_of_stock: number | null
}

export interface ProductDetails {
  product: Product
  sales: WeeklySalesRecord[]
  inventory: WeeklyInventoryRecord[]
}


export async function getProducts(): Promise<Product[]> {
  const response = await fetch(`${API_URL}/api/products`)

  if (!response.ok) {
    throw new Error(`Unable to retrieve products: ${response.status}`)
  }

  return response.json()
}


export async function getProductDetails(
  sku: string
): Promise<ProductDetails> {

  const response = await fetch(
    `${API_URL}/api/products/${encodeURIComponent(sku)}`
  )

  if (!response.ok) {
    throw new Error(`Unable to retrieve product: ${response.status}`)
  }

  return response.json()
}
