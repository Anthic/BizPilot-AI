import { AuthState } from "@/types";
import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import { RootState } from "../store";


export const initialState: AuthState = {
  businessId: null,
  businessName: null,
  currency: 'USD',
  userEmail: null,
  isAuthenticated: false,
};
export const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setBusinessContext: (
      state,
      action: PayloadAction<{
        businessId: string;
        businessName: string;
        currency: string;
        userEmail: string;
      }>
    ) => {
      state.businessId = action.payload.businessId;
      state.businessName = action.payload.businessName;
      state.currency = action.payload.currency;
      state.userEmail = action.payload.userEmail;
      state.isAuthenticated = true;
    },
    clearAuth: (state) => {
      state.businessId = null;
      state.businessName = null;
      state.currency = 'USD';
      state.userEmail = null;
      state.isAuthenticated = false;
    },
  },
});
export const { setBusinessContext, clearAuth } = authSlice.actions;
export default authSlice.reducer;
// ── Selectors (Display-Only) ─────────────────────────────────────────────
export const selectBusinessDisplayName = (state: RootState) =>
  state.auth.businessName;
export const selectDisplayCurrency = (state: RootState) =>
  state.auth.currency;
export const selectUserEmail = (state: RootState) =>
  state.auth.userEmail;
export const selectIsAuthenticated = (state: RootState) =>
  state.auth.isAuthenticated;