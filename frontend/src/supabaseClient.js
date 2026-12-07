import { createClient } from '@supabase/supabase-js'

const SUPABASE_URL = import.meta.env.VITE_SUPABASE_URL || 'https://tlvqqmvcrnaiyfucvcjw.supabase.co'
const SUPABASE_ANON_KEY = import.meta.env.VITE_SUPABASE_ANON_KEY || 'sb_publishable_Taj7x55m_JXYlkGPpzZx_Q_kkyDDrXF'

export const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY)
