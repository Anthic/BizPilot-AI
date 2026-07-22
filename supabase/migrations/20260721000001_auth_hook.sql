-- Supabase Custom Access Token Hook
-- IMPORTANT: Must accept (event jsonb) and return jsonb — this is required by Supabase.
-- Without this exact signature, the function won't appear in the Auth Hooks dropdown.
CREATE OR REPLACE FUNCTION public.add_business_id_to_jwt(event jsonb)
RETURNS jsonb
LANGUAGE plpgsql
STABLE
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
    business_uuid uuid;
    user_id       uuid;
    claims        jsonb;
BEGIN
    -- Extract user_id from the hook event payload
    user_id := (event ->> 'user_id')::uuid;

    -- Look up this user's business_id
    SELECT business_id INTO business_uuid
    FROM public.users
    WHERE id = user_id;

    -- Get existing claims from the event
    claims := event -> 'claims';

    -- Inject business_id into claims if found
    IF business_uuid IS NOT NULL THEN
        claims := jsonb_set(claims, '{business_id}', to_jsonb(business_uuid::text));
    END IF;

    -- Return the modified event with updated claims
    RETURN jsonb_set(event, '{claims}', claims);
END;
$$;