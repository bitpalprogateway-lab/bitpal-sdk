export type TetherRequest = { amount: number; currency: 'USDT'; network: 'BEP20' | 'TRC20' | 'ERC20'; language?: 'fa' | 'en' | 'ar'; order_id: string };
export type TomanQuoteRequest = { amount_toman: number; network: TetherRequest['network']; language?: TetherRequest['language']; order_id: string };
export type CardRequest = { orderId: string; deviceId: string; shopId?: string; amountToman: number; rail?: 'card' | 'shaba'; trackingMode?: 'coded' | 'exact'; distribution?: 'same' | 'multiple'; expiresInMinutes?: number };
export type CardResponse = { id: number; orderId: string; requestedToman: number; amountToman: number; state: string; checkoutPath: string };
