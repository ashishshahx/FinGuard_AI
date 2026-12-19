/**
 * Human-readable translations for model feature names and entity link columns.
 * Preserves original keys for backend requests and expandable technical views.
 */

export const HUMAN_FEATURE_LABELS: Record<string, string> = {
  TransactionAmt: "Payment Amount",
  TransactionAmtLog: "Payment Amount (Log Scale)",
  TransactionDT: "Transaction Time",
  TransactionHour: "Hour of Transaction",
  TransactionDay: "Day of Transaction",
  ProductCD_freq: "Product Category Activity",
  card1: "Card Account",
  card2: "Card Network",
  card3: "Card Issuing Region",
  card4_freq: "Card Usage History",
  card5: "Card Type",
  card6_freq: "Card Payment Category",
  addr1: "Billing Area",
  addr2: "Billing Country",
  P_emaildomain_freq: "Buyer Email Activity",
  R_emaildomain_freq: "Email Activity",
  DeviceType_freq: "Device Type Activity",
  DeviceInfo_freq: "Device Model Activity",
};

export const HUMAN_FEATURE_DESCRIPTIONS: Record<string, string> = {
  TransactionAmt: "Total amount of the payment in USD",
  TransactionAmtLog: "Scaled payment amount used by the model",
  TransactionDT: "Time offset when the payment occurred",
  TransactionHour: "Hour of the day the payment was made",
  TransactionDay: "Day index of the payment",
  ProductCD_freq: "How common this product category is",
  card1: "Primary payment card identifier",
  card2: "Card issuer or network identifier",
  card3: "Region code for the card issuer",
  card4_freq: "How frequently this card brand appears",
  card5: "Card sub-type identifier",
  card6_freq: "Share of debit vs. credit card usage",
  addr1: "Billing ZIP or area code",
  addr2: "Billing country code",
  P_emaildomain_freq: "How common the buyer email provider is",
  R_emaildomain_freq: "How common the recipient email provider is",
  DeviceType_freq: "How common the device category is",
  DeviceInfo_freq: "How common the specific device model is",
};

export const HUMAN_ENTITY_LABELS: Record<string, string> = {
  card1: "Shared Card Details",
  "card1+addr1": "Shared Card & Billing Area",
  card2: "Card Network",
  card3: "Card Region",
  card4: "Card Brand",
  card5: "Card Sub-Type",
  card6: "Card Category",
  addr1: "Billing Area",
  addr2: "Billing Country",
  ProductCD: "Product Category",
  P_emaildomain: "Buyer Email",
  R_emaildomain: "Receiver Email",
  DeviceType: "Device Type",
  DeviceInfo: "Device Model",
  id_01: "Account Signal 1",
  id_02: "Account Signal 2",
  id_03: "Account Signal 3",
  id_05: "Account Signal 5",
  id_06: "Account Signal 6",
};

export function getHumanFeatureLabel(featureName: string): string {
  return HUMAN_FEATURE_LABELS[featureName] ?? featureName;
}

export function getHumanEntityLabel(entityColumn: string | null | undefined): string {
  if (!entityColumn) return "Shared Payment Detail";
  return HUMAN_ENTITY_LABELS[entityColumn] ?? entityColumn;
}
