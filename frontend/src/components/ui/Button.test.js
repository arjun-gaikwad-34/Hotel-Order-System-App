import { render, screen } from '@testing-library/react';
import Button from './Button';

test('renders Button component', () => {
    render(<Button>Click Me</Button>);
    const buttonElement = screen.getByText(/Click Me/i);
    expect(buttonElement).toBeInTheDocument();
});