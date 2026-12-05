import React from 'react';
import {render,screen} from '@testing-library/react';
import {describe,it,expect,vi} from 'vitest';
import ErrorBoundary from '../components/ErrorBoundary.jsx';
const Boom=()=>{throw new Error('boom')};
describe('ErrorBoundary',()=>{
 it('shows a friendly message instead of a blank page',()=>{vi.spyOn(console,'error').mockImplementation(()=>{});render(<ErrorBoundary><Boom/></ErrorBoundary>);expect(screen.getByRole('alert')).toBeTruthy();expect(screen.getByText('Something went wrong')).toBeTruthy()});
 it('renders children when nothing fails',()=>{render(<ErrorBoundary><p>fine</p></ErrorBoundary>);expect(screen.getByText('fine')).toBeTruthy()});
});
