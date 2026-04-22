export const storeLocations = [
  {
    id: 1,
    name: "DEL MAR",
    displayName: "El Pueblo Mexican Food & Bar - Del Mar",
    address: "2673 Via De La Valle suite c, Del Mar, CA 92014, USA"
  },
  {
    id: 2,
    name: "CARMEL VALLEY",
    displayName: "El Pueblo Mexican Food & Bar - Carmel Valley",
    address: "5965 Village Way e107, San Diego, CA 92130, USA"
  },
  {
    id: 3,
    name: "CARLSBAD",
    displayName: "El Pueblo Mexican Food - Carlsbad",
    address: "7720 Rancho Santa Fe Rd, Carlsbad, CA 92009, USA"
  },
  {
    id: 4,
    name: "CARDIFF",
    displayName: "El Pueblo Mexican Food - Cardiff",
    address: "820 Birmingham Dr, Cardiff, CA 92007, USA"
  },
  {
    id: 5,
    name: "LA JOLLA",
    displayName: "El Pueblo Mexican Food - La Jolla",
    address: "564 Pearl St, La Jolla, CA 92037"
  }
];

export function getStoreById(id) {
  const numericId = Number(id);
  return storeLocations.find((store) => store.id === numericId) || null;
}
