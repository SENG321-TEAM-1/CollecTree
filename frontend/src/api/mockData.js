/**
 * Mock data matching the schemas and examples in api/openapi.yaml.
 * Used while backend endpoints are under development (controlled by VITE_USE_MOCKS).
 */

export const mockCurrentUser = {
  id: 1,
  username: 'ata_minigt',
  itemCount: 3,
};

export const mockPublicUser = {
  id: 2,
  username: 'berke_diecast',
  itemCount: 312,
};

export const mockModels = [
  {
    id: 1042,
    name: 'Nissan Skyline GT-R (R34) V-Spec Lightning Yellow (MGT00762)',
    brand: 'MiniGT',
    scale: '1:64',
    series: '',
    currentPrice: 668.06,
  },
  {
    id: 1043,
    name: 'Porsche 911 (992) GT3 RS Weissach Package White (MGT00853)',
    brand: 'MiniGT',
    scale: '1:64',
    series: '',
    currentPrice: 955.46,
  },
  {
    id: 1044,
    name: 'Lamborghini Huracan GT3 EVO2 Presentation Green (MGT00687)',
    brand: 'MiniGT',
    scale: '1:64',
    series: '',
    currentPrice: 1260.5,
  },
  {
    id: 1045,
    name: "'71 Datsun Bluebird 510 Wagon (Car Culture Japan Historics)",
    brand: 'Hot Wheels',
    scale: '1:64',
    series: 'Car Culture Japan Historics',
    currentPrice: 3528.89,
  },
  {
    id: 1046,
    name: 'Ferrari Enzo Red (Hot Wheels Classics 1:18)',
    brand: 'Hot Wheels',
    scale: '1:18',
    series: '',
    currentPrice: null,
  },
];

export const mockCollectionItems = [
  {
    id: 5521,
    owner: 'ata_minigt',
    model: mockModels[0],
    openForTrade: true,
    purchasePrice: 450.0,
    purchaseDate: '2026-09-14',
  },
  {
    id: 5522,
    owner: 'ata_minigt',
    model: mockModels[1],
    openForTrade: true,
    purchasePrice: 800.0,
    purchaseDate: '2026-10-02',
  },
  {
    id: 5523,
    owner: 'ata_minigt',
    model: mockModels[4],
    openForTrade: false,
    purchasePrice: 4200.0,
    purchaseDate: '2026-10-20',
  },
];

export const mockPublicCollectionItems = [
  {
    id: 7310,
    owner: 'berke_diecast',
    model: mockModels[2],
    openForTrade: true,
  },
  {
    id: 7311,
    owner: 'berke_diecast',
    model: mockModels[3],
    openForTrade: false,
  },
];

export const mockPortfolio = {
  itemCount: 3,
  totalPurchasePrice: 5450.0,
  totalCurrentValue: 5823.52,
  profitLoss: 373.52,
};

export const mockPortfolioHistory = [
  { date: '2026-11-10', totalPurchasePrice: 5450.0, totalCurrentValue: 5620.0 },
  { date: '2026-11-15', totalPurchasePrice: 5450.0, totalCurrentValue: 5710.4 },
  { date: '2026-11-20', totalPurchasePrice: 5450.0, totalCurrentValue: 5790.15 },
  { date: '2026-11-25', totalPurchasePrice: 5450.0, totalCurrentValue: 5823.52 },
];

export const mockPriceHistory = [
  { date: '2026-11-10', price: 615.0 },
  { date: '2026-11-15', price: 642.5 },
  { date: '2026-11-20', price: 655.2 },
  { date: '2026-11-25', price: 668.06 },
];

export const mockOffers = [
  {
    id: 311,
    sender: 'berke_diecast',
    receiver: 'ata_minigt',
    targetItemId: 5521,
    offeredItemIds: [7310],
    cashAmount: 150.0,
    status: 'PENDING',
    createdAt: '2026-11-24T14:20:00Z',
  },
  {
    id: 312,
    sender: 'ata_minigt',
    receiver: 'berke_diecast',
    targetItemId: 7310,
    offeredItemIds: [5522],
    cashAmount: 300.0,
    status: 'PENDING',
    createdAt: '2026-11-25T09:10:00Z',
  },
  {
    id: 305,
    sender: 'ata_minigt',
    receiver: 'elif_collector',
    targetItemId: 4201,
    offeredItemIds: [],
    cashAmount: 600.0,
    status: 'ACCEPTED',
    createdAt: '2026-11-18T11:00:00Z',
  },
  {
    id: 306,
    sender: 'kemal_qa',
    receiver: 'ata_minigt',
    targetItemId: 5521,
    offeredItemIds: [],
    cashAmount: 550.0,
    status: 'CANCELLED',
    createdAt: '2026-11-18T11:05:00Z',
  },
];

export const mockConversations = [
  {
    id: 14,
    otherUser: 'berke_diecast',
    lastMessage: 'Great, once you accept Offer #312 we can meet at the engineering building!',
  },
  {
    id: 15,
    otherUser: 'elif_collector',
    lastMessage: 'Thanks for accepting Offer #305! Let us meet tomorrow for the handover.',
  },
];

export const mockMessages = [
  {
    id: 101,
    sender: 'ata_minigt',
    text: 'Hi Berke! Is your MiniGT Huracan MGT00687 still sealed in its box?',
    sentAt: '2026-11-25T10:12:00Z',
  },
  {
    id: 102,
    sender: 'berke_diecast',
    text: 'Hi Ata! Yes, sealed in its box. Your GT3 RS + 300 TRY offer looks fair.',
    sentAt: '2026-11-25T10:15:00Z',
  },
  {
    id: 103,
    sender: 'ata_minigt',
    text: 'Great, once you accept Offer #312 we can meet at the engineering building!',
    sentAt: '2026-11-25T10:18:00Z',
  },
];
