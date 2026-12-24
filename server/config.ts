// Public settings of the shared SpareNets account system. Both values are sent to every browser by
// design (the key is the "publishable" one); nothing in this file is a secret. Secrets never live in the repository.

export const ACCOUNTS = {
  url: 'https://ltoyrvinmkvoycekggim.supabase.co',
  key: 'sb_publishable_KK_q03RTdr2VS93XofAPIw_6dYPFSbq',
};

// Company accounts that are super admins from their first sign-in on. Lower case. The other company
// levels (operations, finance) are given on the admins page of the console.
export const SUPER_ADMINS: string[] = ['develop@metaware.group'];
