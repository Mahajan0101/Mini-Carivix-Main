import { supabase } from '../lib/supabase';
import { userService } from './userService';

export interface User {
    id: string;
    firstName: string;
    lastName: string;
    name: string;
    email: string;
    phone: string;
    password?: string;
    joinedDate: string;
    company?: string;
    title?: string;
    location?: {
        lat: number;
        lng: number;
    };
    avatar?: string;
}

export const authService = {
    signup: async (firstName: string, lastName: string, email: string, phone: string, password: string, location?: { lat: number; lng: number }): Promise<User> => {
        const { data, error } = await supabase.auth.signUp({
            email,
            password,
            phone,
            options: {
                data: {
                    first_name: firstName,
                    last_name: lastName,
                    name: `${firstName} ${lastName}`,
                    phone: phone,
                    company: 'Acme Corporation', // Default
                    title: 'Data Analyst', // Default
                    location: location
                },
            },
        });

        if (error) throw new Error(error.message);
        if (!data.user) throw new Error('Signup successful but no user data returned');

        // Record the initial login/signup location in history
        if (location) {
            await userService.recordLogin(data.user.id, location);
        }

        return {
            id: data.user.id,
            firstName: data.user.user_metadata.first_name || firstName,
            lastName: data.user.user_metadata.last_name || lastName,
            name: data.user.user_metadata.name || `${firstName} ${lastName}`,
            email: data.user.email || email,
            phone: data.user.user_metadata.phone || phone,
            joinedDate: data.user.created_at,
            company: data.user.user_metadata.company,
            title: data.user.user_metadata.title,
            location: data.user.user_metadata.location
        };
    },

    login: async (email: string, password: string, location?: { lat: number; lng: number }): Promise<User> => {
        // Update user metadata with current location on every login
        const { data, error } = await supabase.auth.signInWithPassword({
            email,
            password,
        });

        if (error) throw new Error(error.message);
        if (!data.user) throw new Error('Login successful but no user data returned');

        // Update identity metadata with the latest location
        if (location) {
            await supabase.auth.updateUser({
                data: { location }
            });
            // Record login location in dedicated history table
            await userService.recordLogin(data.user.id, location);
        }

        return {
            id: data.user.id,
            firstName: data.user.user_metadata.first_name || '',
            lastName: data.user.user_metadata.last_name || '',
            name: data.user.user_metadata.name || 'User',
            email: data.user.email || email,
            phone: data.user.user_metadata.phone || '',
            joinedDate: data.user.created_at,
            company: data.user.user_metadata.company,
            title: data.user.user_metadata.title,
            location: location || data.user.user_metadata.location,
            avatar: data.user.user_metadata.avatar
        };
    },

    logout: async (): Promise<void> => {
        const { error } = await supabase.auth.signOut();
        if (error) throw new Error(error.message);
    },

    getCurrentUser: async (): Promise<User | null> => {
        const { data: { session } } = await supabase.auth.getSession();

        if (!session?.user) return null;

        const user = session.user;
        return {
            id: user.id,
            firstName: user.user_metadata.first_name || '',
            lastName: user.user_metadata.last_name || '',
            name: user.user_metadata.name || 'User',
            email: user.email || '',
            phone: user.user_metadata.phone || '',
            joinedDate: user.created_at,
            title: user.user_metadata.title,
            location: user.user_metadata.location,
            avatar: user.user_metadata.avatar
        };
    },

    updateProfile: async (updates: Partial<User>): Promise<User> => {
        const { data, error } = await supabase.auth.updateUser({
            data: {
                first_name: updates.firstName,
                last_name: updates.lastName,
                name: updates.name,
                phone: updates.phone,
                company: updates.company,
                title: updates.title,
                location: updates.location,
                avatar: updates.avatar
            }
        });

        if (error) throw new Error(error.message);
        if (!data.user) throw new Error('Update failed');

        return {
            id: data.user.id,
            firstName: data.user.user_metadata.first_name || '',
            lastName: data.user.user_metadata.last_name || '',
            name: data.user.user_metadata.name || 'User',
            email: data.user.email || '',
            phone: data.user.user_metadata.phone || '',
            joinedDate: data.user.created_at,
            company: data.user.user_metadata.company,
            title: data.user.user_metadata.title,
            location: data.user.user_metadata.location
        };
    },

    deleteAccount: async (): Promise<void> => {
        // In a real app, this would call a server-side function to delete user data
        // For this demo, we'll just sign out the user
        const { error } = await supabase.auth.signOut();
        if (error) throw new Error(error.message);
    },

    signOutAll: async (): Promise<void> => {
        const { error } = await supabase.auth.signOut({ scope: 'global' });
        if (error) throw new Error(error.message);
    }
};
