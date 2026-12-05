import {createContext,useContext} from 'react';
export const Ctx = createContext();
export const useMe = () => useContext(Ctx);
